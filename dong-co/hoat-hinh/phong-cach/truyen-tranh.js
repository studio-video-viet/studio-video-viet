// Truyện Tranh Pop: viền đen dày, chấm tram, tia tốc độ, chữ Bangers.
import { rng } from '../engine/lib.js';

const NEN = ['#FFE14D', '#5CD3FF', '#FF8FB8'];
export default {
  id: 'truyen-tranh', ten: 'Truyện Tranh Pop', moTa: 'Pop-art, chấm tram, tia tốc độ. Mạnh, ồn, hợp tin sốc và deal.',
  mau: {
    nen: '#FFE14D', chu: '#FFFFFF', chuThe: '#FFFFFF', chuNhan: '#FFFFFF', net: '#111111',
    than: '#FFF7E8', mai: '#FF2E4C', nhan: '#FF2E4C', phu: '#1EA7FD', sang: '#FFFFFF', ma: '#FF8FA3', toi: '#111111',
    the: '#FFFFFF', vang: '#FFE14D', tot: '#2BD96B', xau: '#FF2E4C',
  },
  phong: { tieuDe: 'Bangers', nang: 400, than: 'Baloo', nangThan: 800 },
  but: { net: 10, to: 'cham', ve: 'muc', bong: { dx: 12, dy: 12, mau: '#111111' } },
  chu: { vien: 12, vienMau: '#111111', bong: { dx: 9, dy: 9, mau: '#111111' } },
  phuDe: { nen: 'rgba(17,17,17,0.92)', chu: '#FFFFFF', sang: '#FFE14D' },
  chuyen: 'chop',
  nen(ctx, W, H, t, c, i) {
    ctx.fillStyle = NEN[i % 3]; ctx.fillRect(0, 0, W, H);
    // tia tốc độ
    const r = rng(i + 1);
    ctx.save(); ctx.translate(W / 2, H * 0.45); ctx.fillStyle = 'rgba(255,255,255,0.45)';
    for (let k = 0; k < 40; k++) { const a = r() * Math.PI * 2 + t * 0.05, d = 0.03 + r() * 0.03; ctx.beginPath(); ctx.moveTo(Math.cos(a) * 250, Math.sin(a) * 250); ctx.lineTo(Math.cos(a - d) * 1500, Math.sin(a - d) * 1500); ctx.lineTo(Math.cos(a + d) * 1500, Math.sin(a + d) * 1500); ctx.fill(); }
    ctx.restore();
    // chấm tram góc
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    for (let y = 0; y < H; y += 26) for (let x = 0; x < W; x += 26) { const k = Math.max(0, 1 - Math.hypot(x - W, y - H) / 900); if (k > 0) { ctx.beginPath(); ctx.arc(x + (y / 26 % 2) * 13, y, 11 * k, 0, 7); ctx.fill(); } }
    ctx.strokeStyle = '#111'; ctx.lineWidth = 16; ctx.strokeRect(8, 8, W - 16, H - 16);
  },
};
