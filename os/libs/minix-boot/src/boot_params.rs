//! Boot-parameter normalization for `KernelInfo.param_buf`.
//!
//! The channel is the C-compatible fixed array `char param_buf[1024]`: a
//! sequence of NUL-terminated `key=value` records. This module owns the one
//! normalization rule every boot leg shares, so the UEFI LoadOptions leg and
//! the DTB `/chosen/bootargs` leg cannot drift into two formats.
//!
//! `[ARCH: parameter-table semantics normalized]` — ten observable divergences from C's
//! `mb_set_param`, each a deliberate rewrite of a defect carrier: duplicate
//! keys are first-wins/reject
//! (C's broken delete leaves two records); C accepts command-line records
//! with generated names, then the generated key deletes or replaces them;
//! no `BOARD` record is generated at all.
//!
//! Rules (frozen by the design):
//! - input records are separated by NUL, space, tab, CR, or LF (UEFI passes
//!   NUL-terminated records; DTB bootargs is a space-separated string);
//! - every record must be printable ASCII with a non-empty key and a `=`;
//! - `ARCH` is generated from the compile target; `BOARD` is a reserved key
//!   with no producing leg, so no record is generated for it;
//! - external input may not override the generated `ARCH` or reserved `BOARD` keys;
//! - duplicate ordinary keys: the first record wins, later ones are rejected;
//! - capacity is enforced per whole record: a record that does not fit is
//!   dropped together with every later record (no half `key=value`).

/// Capacity of the C-compatible `param_buf` channel (bytes).
pub const PARAM_BUF_CAP: usize = 1024;

/// Result of one normalization pass.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct ParamStats {
    /// Bytes written to the output buffer (always <= [`PARAM_BUF_CAP`]).
    pub bytes: usize,
    /// Malformed, non-ASCII, internal-key or duplicate records that were
    /// skipped on their own merits.
    pub rejected: usize,
    /// Records dropped for lack of capacity: the first record that does not
    /// fit closes the gate, and every later well-formed record counts as
    /// dropped (malformed or internal-key records are still rejected instead).
    pub dropped: usize,
}

/// Name of the compile-target architecture, used for the generated `ARCH`
/// key. The value is display/diagnostic data: no in-repo consumer reads it
/// (the C-side `env_get_param` users are the only readers).
pub const fn arch_name() -> &'static str {
    #[cfg(target_arch = "x86_64")]
    {
        "x86_64"
    }
    #[cfg(target_arch = "aarch64")]
    {
        "aarch64"
    }
    #[cfg(target_arch = "riscv64")]
    {
        "riscv64"
    }
    #[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64", target_arch = "riscv64")))]
    {
        "unknown"
    }
}

fn is_separator(byte: u8) -> bool {
    byte == 0 || byte == b' ' || byte == b'\t' || byte == b'\r' || byte == b'\n'
}

fn is_printable_ascii(bytes: &[u8]) -> bool {
    bytes.iter().all(|&byte| (0x20..=0x7e).contains(&byte))
}

/// Append one generated record, returning the new length or `None` when it
/// does not fit.
fn append_record(out: &mut [u8], len: usize, record: &[u8]) -> Option<usize> {
    let end = len.checked_add(record.len())?.checked_add(1)?;
    if end >= out.len() {
        return None;
    }
    for (dst, src) in out[len..len + record.len()].iter_mut().zip(record.iter()) {
        *dst = *src;
    }
    out[len + record.len()] = 0;
    out[end] = 0;
    Some(end)
}

/// True when the already-written output contains `key` as a whole record key.
fn output_has_key(out: &[u8], len: usize, key: &[u8]) -> bool {
    let mut start = 0usize;
    while start < len {
        let end = match out[start..len].iter().position(|&byte| byte == 0) {
            Some(offset) => start + offset,
            None => return false,
        };
        let record = &out[start..end];
        if let Some(eq) = record.iter().position(|&byte| byte == b'=')
            && &record[..eq] == key {
                return true;
            }
        start = end + 1;
    }
    false
}

/// Normalize `input` into `out`, generating `ARCH` ahead of the external records.
pub fn normalize_param_buf(input: &[u8], out: &mut [u8]) -> ParamStats {
    let cap = out.len().min(PARAM_BUF_CAP);
    let out = &mut out[..cap];
    // Manual zeroing: the bare-metal boot faces link without libc, and a
    // compiler-emitted `memset` here would turn a missing symbol into a hang.
    for byte in out.iter_mut() {
        *byte = 0;
    }

    let mut stats = ParamStats::default();
    let mut len = 0usize;

    let mut arch = [0u8; 32];
    let mut arch_len = 0usize;
    for &byte in b"ARCH=" {
        arch[arch_len] = byte;
        arch_len += 1;
    }
    for &byte in arch_name().as_bytes() {
        arch[arch_len] = byte;
        arch_len += 1;
    }
    match append_record(out, len, &arch[..arch_len]) {
        Some(next) => len = next,
        None => return stats,
    }

    let mut dropped = false;
    for record in input.split(|&byte| is_separator(byte)) {
        if record.is_empty() {
            continue;
        }
        let valid = is_printable_ascii(record)
            && record
                .iter()
                .position(|&byte| byte == b'=')
                .is_some_and(|eq| eq > 0);
        if !valid {
            stats.rejected += 1;
            continue;
        }
        let eq = record.iter().position(|&byte| byte == b'=').expect("checked above");
        let key = &record[..eq];
        if key.eq_ignore_ascii_case(b"ARCH") || key.eq_ignore_ascii_case(b"BOARD") {
            stats.rejected += 1;
            continue;
        }
        if dropped {
            // The capacity gate closed on an earlier record: this one is
            // dropped for the same reason, not rejected on its own merits.
            stats.dropped += 1;
            continue;
        }
        if output_has_key(out, len, key) {
            stats.rejected += 1;
            continue;
        }
        match append_record(out, len, record) {
            Some(next) => len = next,
            None => {
                dropped = true;
                stats.dropped += 1;
            }
        }
    }

    stats.bytes = len;
    stats
}

#[cfg(test)]
mod tests {
    use super::*;
    use alloc::vec::Vec;

    fn records(out: &[u8], stats: ParamStats) -> Vec<&str> {
        let mut result = Vec::new();
        let mut start = 0usize;
        while start < stats.bytes {
            let end = out[start..stats.bytes]
                .iter()
                .position(|&byte| byte == 0)
                .map(|offset| start + offset)
                .expect("records are NUL-terminated");
            result.push(core::str::from_utf8(&out[start..end]).unwrap());
            start = end + 1;
        }
        result
    }

    #[test]
    fn generates_arch_first() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"FOO=bar", &mut out);
        assert!(stats.bytes > 0);
        assert_eq!(stats.rejected, 0);
        assert_eq!(stats.dropped, 0);
        let records = records(&out, stats);
        assert!(records[0].starts_with("ARCH="));
        assert_eq!(records[1], "FOO=bar");
    }

    #[test]
    fn a_record_that_leaves_one_byte_is_kept() {
        let size = b"ARCH=".len() + arch_name().len() + 1 + b"A=1\0".len() + 1;
        let mut out = alloc::vec![0u8; size];
        let stats = normalize_param_buf(b"A=1", &mut out);
        assert!(records(&out, stats).contains(&"A=1"), "one spare byte must keep the record");
    }

    #[test]
    fn a_record_that_exactly_fills_the_buffer_is_dropped() {
        let size = b"ARCH=".len() + arch_name().len() + 1 + b"A=1\0".len();
        let mut out = alloc::vec![0u8; size];
        let stats = normalize_param_buf(b"A=1", &mut out);
        assert!(!records(&out, stats).contains(&"A=1"), "exact fit must leave the C-style double NUL");
    }

    #[test]
    fn caps_the_output_at_the_smaller_of_out_len_and_param_cap() {
        // `let cap = out.len().min(PARAM_BUF_CAP)` — drop the `.min` and a
        // larger `out` would be indexed past `PARAM_BUF_CAP`.
        let mut small = [0u8; 24];
        let stats = normalize_param_buf(b"", &mut small);
        assert!(stats.bytes <= 24, "never writes past the caller's buffer");

        // A buffer LARGER than PARAM_BUF_CAP must still be capped there: only
        // a caller that passes more than 1024 bytes can reach the `.min` arm.
        // The input has to be a run of *valid, distinct-key* records long
        // enough to fill the cap — malformed records are rejected before the
        // capacity gate, and duplicate keys never reach it either.
        let mut many = [0u8; PARAM_BUF_CAP + 64];
        let mut input = [0u8; 1500];
        let mut at = 0usize;
        for i in 0..300u16 {
            // Two-letter keys, all distinct: `aa=1\0`, `ab=1\0`, …
            input[at] = b'a' + (i / 26) as u8;
            input[at + 1] = b'a' + (i % 26) as u8;
            input[at + 2..at + 5].copy_from_slice(b"=1\0");
            at += 5;
        }
        let stats = normalize_param_buf(&input[..at], &mut many);
        assert!(
            stats.bytes <= PARAM_BUF_CAP,
            "writes must stop at PARAM_BUF_CAP, not at the caller's length"
        );
        assert!(stats.dropped > 0, "the capacity gate must have closed");

        // A buffer too small even for the ARCH record yields zero bytes: the
        // writer returns `None` and the caller stops instead of truncating.
        let mut tiny = [0u8; 8];
        let stats = normalize_param_buf(b"LONG=1", &mut tiny);
        assert_eq!(stats.bytes, 0, "no partial record may be written");
        assert_eq!(tiny, [0u8; 8], "the buffer stays untouched");
    }

    /// The generated `ARCH` value is the compile target's name, not a
    /// placeholder: a wrong value silently mislabels the boot.
    #[test]
    fn arch_name_is_the_compile_target() {
        let expected = if cfg!(target_arch = "x86_64") {
            "x86_64"
        } else if cfg!(target_arch = "aarch64") {
            "aarch64"
        } else if cfg!(target_arch = "riscv64") {
            "riscv64"
        } else {
            "unknown"
        };
        assert_eq!(arch_name(), expected);
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"", &mut out);
        let expect_prefix = "ARCH=";
        let found = records(&out, stats)
            .into_iter()
            .find(|r| r.starts_with(expect_prefix))
            .expect("the ARCH record is always generated");
        assert_eq!(&found[expect_prefix.len()..], expected);
        // `ARCH` is the first record: consumers that scan the buffer in order
        // see the generated key before any input-derived one.
        assert!(records(&out, stats)[0].starts_with(expect_prefix));
    }

    #[test]
    fn splits_nul_and_whitespace_records() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"A=1\0B=2 C=3\tD=4\r\nE=5", &mut out);
        let records = records(&out, stats);
        assert_eq!(&records[1..], &["A=1", "B=2", "C=3", "D=4", "E=5"]);
    }

    #[test]
    fn rejects_internal_key_override() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"ARCH=evil\0board=fake\0GOOD=1", &mut out);
        let records = records(&out, stats);
        assert_eq!(stats.rejected, 2);
        assert!(records.contains(&"GOOD=1"));
        assert!(!records.iter().any(|record| record.contains("evil")));
        assert!(!records.iter().any(|record| record.contains("fake")));
    }

    #[test]
    fn rejects_internal_keys_regardless_of_case() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"arch=evil\0Board=fake\0GOOD=1", &mut out);
        let records = records(&out, stats);
        assert_eq!(stats.rejected, 2);
        assert!(records[0].starts_with("ARCH="));
        assert!(records.contains(&"GOOD=1"));
        assert!(!records.iter().any(|r| {
            r.to_ascii_lowercase().starts_with("arch=") && !r.starts_with("ARCH=")
        }));
        assert!(!records.iter().any(|r| r.to_ascii_lowercase().starts_with("board=")));
    }

    #[test]
    fn space_separated_generated_keys_are_rejected() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"ARCH=probe BOARD=qemu FOO=bar", &mut out);
        let records = records(&out, stats);
        assert_eq!(stats.rejected, 2);
        assert!(records.contains(&"FOO=bar"));
    }

    #[test]
    fn rejects_malformed_and_non_ascii() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"NOEQUALS\0=empty\0K=\xff\0K=\x1f\0K=\x7f\0OK=1", &mut out);
        let records = records(&out, stats);
        assert_eq!(stats.rejected, 5);
        assert_eq!(&records[1..], &["OK=1"]);
    }

    #[test]
    fn rejects_internal_keys_before_a_second_equals() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"ARCH=evil=1\0BOARD=a=b\0=a=b\0X=a=b", &mut out);
        let records = records(&out, stats);
        assert_eq!(stats.rejected, 3);
        assert!(records.contains(&"X=a=b"));
        assert!(!records.iter().any(|r| r.starts_with("ARCH=evil")));
    }

    #[test]
    fn first_duplicate_key_wins() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"K=first\0K=second", &mut out);
        let records = records(&out, stats);
        assert!(records.contains(&"K=first"));
        assert!(!records.contains(&"K=second"));
        assert_eq!(stats.rejected, 1);
    }

    #[test]
    fn duplicate_key_with_equals_in_first_value_still_rejects() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"K=a=b\0K=c", &mut out);
        let records = records(&out, stats);
        assert!(records.contains(&"K=a=b"));
        assert!(!records.contains(&"K=c"));
        assert_eq!(stats.rejected, 1);
    }

    #[test]
    fn drops_tail_records_whole_at_capacity() {
        // A small record, then one that cannot fit, then another small record.
        // If the normalizer merely skipped the big one, `C=1` would fit; the
        // contract is that everything after the first non-fitting record is
        // dropped.
        let mut out = [0u8; 24];
        let stats = normalize_param_buf(b"A=1 BBBBBBBBBBBBBBBBBBBB=2 C=1 =bad", &mut out);
        assert_eq!((stats.dropped, stats.rejected), (2, 1));
        assert!(stats.bytes <= out.len());
        // No half record: the buffer either ends at a NUL or at a whole record.
        if stats.bytes > 0 {
            assert_eq!(out[stats.bytes - 1], 0);
        }
        assert!(!out.windows(3).any(|w| w == b"C=1"));
    }

    #[test]
    fn empty_input_yields_arch_only() {
        let mut out = [0u8; PARAM_BUF_CAP];
        let stats = normalize_param_buf(b"", &mut out);
        let records = records(&out, stats);
        assert_eq!(records.len(), 1);
        assert!(records[0].starts_with("ARCH="));
    }

    #[test]
    fn normalize_properties_hold_for_random_inputs() {
        struct Lcg(u64);
        impl Lcg {
            fn next(&mut self) -> u64 {
                self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1);
                self.0
            }
        }
        const ALPHABET: &[u8] = b"ABCXYZ= \t\0\x7f\xff01";
        let mut rng = Lcg(0x5EED);
        for _ in 0..300 {
            let len = (rng.next() % 256) as usize;
            let input: Vec<u8> = (0..len)
                .map(|_| ALPHABET[(rng.next() as usize) % ALPHABET.len()])
                .collect();
            let mut out = [0u8; PARAM_BUF_CAP];
            let stats = normalize_param_buf(&input, &mut out);
            assert!(stats.bytes <= PARAM_BUF_CAP);
            let records = records(&out, stats);
            assert!(records[0].starts_with("ARCH="), "input={input:?}");
            let mut keys: Vec<&str> = Vec::new();
            for record in &records {
                assert!(record.as_bytes().iter().all(|b| (0x20..=0x7e).contains(b)));
                let eq = record.find('=').expect("output record has '='");
                assert!(eq > 0, "empty key: {record:?}");
                let key = &record[..eq];
                assert!(!keys.iter().any(|k| *k == key),
                        "duplicate key {key:?} in {records:?}");
                keys.push(key);
            }
        }
    }
}
