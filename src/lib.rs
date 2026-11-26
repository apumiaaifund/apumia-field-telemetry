#![no_std]

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct TelemetryFrame {
    pub mission_tick: u64,
    pub delta_v_mm_s: i64,
    pub mass_grams: u64,
    pub checksum: u32,
}

impl TelemetryFrame {
    pub const fn compute_checksum(tick: u64, dv: i64, mass: u64) -> u32 {
        let a = (tick ^ (tick >> 32)) as u32;
        let b = ((dv as u64) ^ ((dv as u64) >> 32)) as u32;
        let c = (mass ^ (mass >> 32)) as u32;
        a.wrapping_mul(2654435761) ^ b.wrapping_mul(2246822519) ^ c
    }

    pub const fn is_valid(&self) -> bool {
        self.mass_grams > 0
            && self.checksum == Self::compute_checksum(self.mission_tick, self.delta_v_mm_s, self.mass_grams)
    }
}
