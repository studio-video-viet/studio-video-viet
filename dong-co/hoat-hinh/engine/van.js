// Vân nền và lớp phủ dùng chung cho các phong cách (giấy, hạt phim, viền tối, đường quét).
import { rng } from './lib.js';

const cache = {};

// tấm nhiễu hạt (tạo một lần, mỗi khung dịch đi một chút để hạt "sống")
export function tamHat(kt = 512, seed = 7, manh = 40) {
  const k = `hat${kt}${seed}${manh}`;
  if (cache[k]) return cache[k];
  const c = Object.assign(document.createElement('canvas'), { width: kt, height: kt });
  const x = c.getContext('2d'), d = x.createImageData(kt, kt), r = rng(seed);
  for (let i = 0; i < d.data.length; i += 4) {
    const v = 128 + (r() - 0.5) * 2 * manh;
    d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255;
  }
  x.putImageData(d, 0, 0);
  return (cache[k] = c);
}

export function phuHat(ctx, W, H, t, doMo = 0.08, fps = 12, che = 'overlay') {
  const tam = tamHat();
  const r = rng(Math.floor(t * fps) + 1);
  ctx.save();
  ctx.globalAlpha = doMo;
  ctx.globalCompositeOperation = che;
  const ox = Math.floor(r() * 512), oy = Math.floor(r() * 512);
  ctx.translate(-ox, -oy);
  ctx.fillStyle = ctx.createPattern(tam, 'repeat');
  ctx.fillRect(ox, oy, W, H);
  ctx.restore();
}

// giấy: nền màu + sợi giấy
export function tamGiay(W, H, mau, seed = 3, soi = 2200) {
  const k = `giay${W}${H}${mau}${seed}`;
  if (cache[k]) return cache[k];
  const c = Object.assign(document.createElement('canvas'), { width: W, height: H });
  const x = c.getContext('2d'), r = rng(seed);
  x.fillStyle = mau; x.fillRect(0, 0, W, H);
  for (let i = 0; i < soi; i++) {
    x.strokeStyle = r() < 0.5 ? 'rgba(0,0,0,0.035)' : 'rgba(255,255,255,0.07)';
    x.lineWidth = 0.6 + r() * 1.4;
    const px = r() * W, py = r() * H, a = r() * Math.PI, l = 6 + r() * 26;
    x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke();
  }
  // vết loang nhẹ
  for (let i = 0; i < 30; i++) {
    const g = x.createRadialGradient(r() * W, r() * H, 0, r() * W, r() * H, 80 + r() * 260);
    g.addColorStop(0, 'rgba(0,0,0,0.025)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
  }
  return (cache[k] = c);
}

export function vienToi(ctx, W, H, manh = 0.5, mau = '0,0,0') {
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.75);
  g.addColorStop(0, `rgba(${mau},0)`); g.addColorStop(1, `rgba(${mau},${manh})`);
  ctx.save(); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
}

export function duongQuet(ctx, W, H, t, buoc = 6, doMo = 0.18) {
  ctx.save();
  ctx.fillStyle = `rgba(0,0,0,${doMo})`;
  for (let y = 0; y < H; y += buoc) ctx.fillRect(0, y, W, buoc / 2);
  const y = ((t * 300) % (H + 300)) - 150;
  const g = ctx.createLinearGradient(0, y - 120, 0, y + 120);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.05)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, y - 120, W, 240);
  ctx.restore();
}
