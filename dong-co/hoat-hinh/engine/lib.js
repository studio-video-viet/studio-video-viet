// Toán học nhỏ dùng chung: nội suy, làm mượt chuyển động, số ngẫu nhiên có hạt giống, nhiễu.
// Mọi thứ đều tất định (cùng t → cùng khung hình) để render song song không lệch.

export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * t;
// 0→1 khi t đi từ a tới b
export const doan = (t, a, b) => clamp((t - a) / (b - a));

// Đường cong làm mượt (đầu vào 0..1)
export const em = {
  ra: (t) => 1 - Math.pow(1 - t, 3),
  vao: (t) => t * t * t,
  vaoRa: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  muot: (t) => t * t * (3 - 2 * t),
  nay: (t, s = 1.7) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2), // vượt nhẹ rồi về
  lo_xo: (t, k = 9, z = 0.32) => 1 - Math.exp(-z * k * t) * Math.cos(k * t * Math.sqrt(1 - z * z)),
  bat: (t) => {
    const n = 7.5625, d = 2.75;
    if (t < 1 / d) return n * t * t;
    if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75;
    if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375;
    return n * (t -= 2.625 / d) * t + 0.984375;
  },
};

// Số ngẫu nhiên có hạt giống
export function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function bam(...xs) {
  let h = 2166136261;
  for (const x of xs) {
    const s = String(x);
    for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  }
  return (h >>> 0) / 4294967296;
}
// Nhiễu giá trị 1D mượt
export function nhieu(x, seed = 0) {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return lerp(bam(i, seed), bam(i + 1, seed), u) * 2 - 1;
}

// Màu
export function hex2rgb(h) {
  h = h.replace('#', '');
  if (h.length === 3) h = h.split('').map((c) => c + c).join('');
  const n = parseInt(h, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
export function rgba(h, a = 1) {
  const [r, g, b] = hex2rgb(h);
  return `rgba(${r},${g},${b},${a})`;
}
export function tron(h1, h2, t) {
  const a = hex2rgb(h1), b = hex2rgb(h2);
  return '#' + a.map((v, i) => Math.round(lerp(v, b[i], t)).toString(16).padStart(2, '0')).join('');
}
