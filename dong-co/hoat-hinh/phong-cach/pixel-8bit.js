// Điểm Ảnh 8-bit: hình bị "vỡ điểm" kiểu máy chơi game cũ, chữ VT323, đường quét màn hình.
import { rng } from '../engine/lib.js';
import { duongQuet } from '../engine/van.js';

export default {
  id: 'pixel-8bit', ten: 'Điểm Ảnh 8-bit', moTa: 'Game cổ điển: hình vỡ điểm, sao lấp lánh, sàn lưới.',
  mau: {
    nen: '#1B1F3B', nen2: '#262B55', chu: '#FFF4D6', chuThe: '#FFF4D6', chuNhan: '#0D0F1F', net: '#0D0F1F',
    than: '#FFCC4D', mai: '#FF5D5D', nhan: '#FF5D5D', phu: '#4DD6FF', sang: '#FFF4D6', ma: '#FF9AA8', toi: '#0D0F1F',
    the: '#3B4380', vang: '#FFCC4D', tot: '#5BE08A', xau: '#FF5D5D',
  },
  phong: { tieuDe: 'VT323', nang: 400, than: 'VT323', nangThan: 400 },
  pixel: 6,
  but: { net: 7, to: 'phang', ve: 'tron', bong: { dx: 12, dy: 12, mau: 'rgba(13,15,31,0.6)' } },
  chu: { bong: { dx: 6, dy: 6, mau: '#0D0F1F' } },
  phuDe: { nen: 'rgba(13,15,31,0.9)', chu: '#FFF4D6', sang: '#FFCC4D' },
  chuyen: 'pixel',
  nen(ctx, W, H, t, c, i) {
    ctx.fillStyle = i % 2 ? this.mau.nen2 : this.mau.nen; ctx.fillRect(0, 0, W, H);
    const r = rng(11);
    for (let k = 0; k < 70; k++) {
      const x = Math.floor(r() * W / 12) * 12, y = Math.floor(r() * H * 0.6 / 12) * 12;
      const s = (Math.floor(t * 4 + k) % 5) === 0 ? 12 : 6;
      ctx.fillStyle = k % 7 ? '#FFF4D6' : '#4DD6FF'; ctx.fillRect(x, y, s, s);
    }
    // sàn lưới phối cảnh
    const y0 = H * 0.62;
    ctx.fillStyle = '#2A1E4F'; ctx.fillRect(0, y0, W, H - y0);
    ctx.strokeStyle = '#FF5D5D'; ctx.lineWidth = 4;
    for (let k = 0; k < 14; k++) { const p = ((k + (t * 2) % 1) / 14); const y = y0 + Math.pow(p, 2.2) * (H - y0); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    for (let k = -10; k <= 10; k++) { ctx.beginPath(); ctx.moveTo(W / 2 + k * 20, y0); ctx.lineTo(W / 2 + k * 180, H); ctx.stroke(); }
  },
  lopPhu(ctx, W, H, t) { duongQuet(ctx, W, H, t, 6, 0.16); },
};
