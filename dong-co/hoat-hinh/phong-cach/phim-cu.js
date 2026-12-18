// Phim Hoạt Hình Xưa: đen trắng ngả nâu, hạt phim, vết xước, nhấp nháy, mở/đóng cảnh bằng vòng tròn.
import { rng } from '../engine/lib.js';
import { phuHat, vienToi } from '../engine/van.js';

export default {
  id: 'phim-cu', ten: 'Phim Hoạt Hình Xưa', moTa: 'Hoạt hình đen trắng thập niên 1930, nét sôi, hạt phim, viền tròn.',
  mau: {
    nen: '#E8E2D0', chu: '#141210', chuThe: '#141210', chuNhan: '#F4F0E4', net: '#141210',
    than: '#F4F0E4', mai: '#2A2622', nhan: '#2A2622', phu: '#6B6358', sang: '#FFFFFF', ma: '#C9BFAE', toi: '#141210',
    the: '#F4F0E4', vang: '#D8CFBD', tot: '#6B6358', xau: '#2A2622',
  },
  phong: { tieuDe: 'Paytone', nang: 400, than: 'Baloo', nangThan: 700 },
  but: { net: 8, rung: 1.6, soi: 12, to: 'phang', ve: 'muc' },
  phuDe: { nen: 'rgba(20,18,16,0.9)', chu: '#F4F0E4', sang: '#FFFFFF' },
  chuyen: 'tron',
  nen(ctx, W, H, t) {
    const g = ctx.createRadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.5, H * 0.7);
    g.addColorStop(0, '#F4F0E4'); g.addColorStop(1, '#B9B09C');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // sàn sân khấu + rèm
    ctx.fillStyle = '#8E8574'; ctx.fillRect(0, H * 0.74, W, H * 0.26);
    ctx.strokeStyle = '#141210'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, H * 0.74); ctx.lineTo(W, H * 0.74); ctx.stroke();
    ctx.fillStyle = '#2A2622';
    for (const s of [0, 1]) { ctx.beginPath(); const x0 = s ? W : 0, d = s ? -1 : 1; ctx.moveTo(x0, 0); ctx.lineTo(x0 + d * 150, 0); ctx.quadraticCurveTo(x0 + d * 60, H * 0.4, x0 + d * 110, H * 0.74); ctx.lineTo(x0, H * 0.74); ctx.fill(); }
  },
  lopPhu(ctx, W, H, t) {
    ctx.save();
    ctx.globalCompositeOperation = 'saturation'; ctx.fillStyle = '#808080'; ctx.fillRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = '#F2E4C4'; ctx.fillRect(0, 0, W, H);
    ctx.restore();
    const r = rng(Math.floor(t * 24));
    ctx.save(); ctx.fillStyle = `rgba(255,250,235,${r() * 0.06})`; ctx.fillRect(0, 0, W, H); ctx.restore();
    ctx.save(); ctx.strokeStyle = 'rgba(20,18,16,0.35)'; ctx.lineWidth = 2;
    for (let k = 0; k < 2; k++) if (r() < 0.6) { const x = r() * W; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + (r() - 0.5) * 20, H); ctx.stroke(); }
    ctx.fillStyle = 'rgba(20,18,16,0.5)'; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.arc(r() * W, r() * H, 1 + r() * 3, 0, 7); ctx.fill(); }
    ctx.restore();
    phuHat(ctx, W, H, t, 0.2, 24);
    vienToi(ctx, W, H, 0.7);
  },
};
