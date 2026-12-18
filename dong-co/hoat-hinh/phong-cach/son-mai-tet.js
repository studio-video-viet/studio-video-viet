// Sơn Mài Tết: nền đỏ sơn mài, hoạ tiết mây vàng, hoa mai rơi. Dùng cho mùa lễ, Tết, khuyến mãi lớn.
import { rgba, rng } from '../engine/lib.js';
import { vienToi, phuHat } from '../engine/van.js';

function may(ctx, x, y, s) {
  // hoạ tiết mây cuộn (vẽ tay bằng code)
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.strokeStyle = '#E9B949'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  for (const [cx, cy, r] of [[0, 0, 40], [60, -14, 30], [-58, -10, 28]]) {
    ctx.beginPath();
    for (let a = 0; a < Math.PI * 3.2; a += 0.12) { const rr = r * (1 - a / (Math.PI * 4)); ctx.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); }
    ctx.stroke();
  }
  ctx.beginPath(); ctx.moveTo(-110, 30); ctx.quadraticCurveTo(0, 60, 110, 30); ctx.stroke();
  ctx.restore();
}

export default {
  id: 'son-mai-tet', ten: 'Sơn Mài Tết', moTa: 'Đỏ sơn mài + vàng kim, hoa mai rơi, hợp Tết và các đợt sale lớn.',
  mau: {
    nen: '#7A0E12', chu: '#FFE7A8', chuThe: '#FFE7A8', chuNhan: '#5A0A0D', net: '#3A0406',
    than: '#F3C766', mai: '#C4161C', nhan: '#E9B949', phu: '#F5E3B3', sang: '#FFF6DE', ma: '#F28C7A', toi: '#2A0204',
    the: '#9E1B1F', vang: '#E9B949', tot: '#5FBF6A', xau: '#FF6B4A',
  },
  phong: { tieuDe: 'Playfair', nang: 800, than: 'Baloo', nangThan: 700 },
  but: { net: 6, to: 'phang', ve: 'tron', bong: { dx: 0, dy: 10, mau: 'rgba(0,0,0,0.35)' } },
  chu: { vien: 6, vienMau: '#3A0406', bong: { dx: 0, dy: 8, mau: '#2A0204' } },
  phuDe: { nen: 'rgba(42,2,4,0.85)', chu: '#FFE7A8', sang: '#FFFFFF' },
  chuyen: 'mo',
  nen(ctx, W, H, t) {
    const g = ctx.createRadialGradient(W / 2, H * 0.4, 100, W / 2, H * 0.5, H * 0.8);
    g.addColorStop(0, '#A3161B'); g.addColorStop(1, '#4A0709');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.globalAlpha = 0.5; may(ctx, 170, 330, 1.1); may(ctx, 920, 700, 0.9); may(ctx, 150, 1250, 0.8); may(ctx, 930, 1600, 1.2); ctx.globalAlpha = 1;
    // hoa mai rơi
    const r = rng(21);
    for (let k = 0; k < 22; k++) {
      const x = (r() * W + Math.sin(t + k) * 40) % W, y = ((r() * H + t * (60 + r() * 60)) % (H + 80)) - 40, q = t * (1 + r()) + k;
      ctx.save(); ctx.translate(x, y); ctx.rotate(q);
      ctx.fillStyle = '#FFD23F';
      for (let p = 0; p < 5; p++) { ctx.rotate(1.2566); ctx.beginPath(); ctx.ellipse(0, -11, 7, 11, 0, 0, 7); ctx.fill(); }
      ctx.fillStyle = '#C4161C'; ctx.beginPath(); ctx.arc(0, 0, 4, 0, 7); ctx.fill();
      ctx.restore();
    }
    ctx.strokeStyle = rgba('#E9B949', 0.8); ctx.lineWidth = 6; ctx.strokeRect(30, 30, W - 60, H - 60);
    ctx.lineWidth = 2; ctx.strokeRect(48, 48, W - 96, H - 96);
  },
  lopPhu(ctx, W, H, t) { vienToi(ctx, W, H, 0.4); phuHat(ctx, W, H, t, 0.05); },
};
