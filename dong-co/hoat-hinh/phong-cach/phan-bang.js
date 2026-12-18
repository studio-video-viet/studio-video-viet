// Bảng Phấn: bảng xanh lớp học, nét phấn rung nhẹ, tô gạch phấn.
import { rgba, rng } from '../engine/lib.js';
import { phuHat, vienToi } from '../engine/van.js';

export default {
  id: 'phan-bang', ten: 'Bảng Phấn', moTa: 'Bảng xanh lớp học, nét phấn rung, hợp mẹo kiểu "cô giáo giảng".',
  mau: {
    nen: '#2E4A3B', chu: '#F4F1E6', chuThe: '#F4F1E6', chuNhan: '#2E4A3B', net: '#F4F1E6',
    than: '#F7E08A', mai: '#F49C8C', nhan: '#FFD66B', phu: '#8FD3E8', sang: '#F4F1E6', ma: '#F49C8C', toi: '#1E3228',
    the: '#36574A', vang: '#FFD66B', tot: '#A6E3A1', xau: '#F49C8C',
  },
  phong: { tieuDe: 'PatrickHand', nang: 400, than: 'PatrickHand', nangThan: 400 },
  but: { toNut: 'phang', net: 6, rung: 1.8, soi: 8, to: 'phan', ve: 'phan' },
  chu: { sang: 6 },
  phuDe: { nen: 'rgba(20,34,27,0.85)', chu: '#F4F1E6', sang: '#FFD66B' },
  chuyen: 'xoa',
  nen(ctx, W, H, t) {
    ctx.fillStyle = this.mau.nen; ctx.fillRect(0, 0, W, H);
    // vệt lau bảng
    const r = rng(5);
    for (let i = 0; i < 14; i++) {
      const x = r() * W, y = r() * H, rx = 200 + r() * 400;
      const g = ctx.createRadialGradient(x, y, 0, x, y, rx);
      g.addColorStop(0, 'rgba(255,255,255,0.05)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g; ctx.fillRect(x - rx, y - rx, rx * 2, rx * 2);
    }
    // khung gỗ + máng phấn
    ctx.fillStyle = '#8A5A35'; ctx.fillRect(0, 0, W, 26); ctx.fillRect(0, 0, 26, H); ctx.fillRect(W - 26, 0, 26, H);
    ctx.fillRect(0, H - 70, W, 70);
    ctx.fillStyle = '#F4F1E6'; ctx.fillRect(760, H - 86, 90, 18);
    ctx.fillStyle = '#F49C8C'; ctx.fillRect(870, H - 84, 60, 16);
  },
  lopPhu(ctx, W, H, t) { phuHat(ctx, W, H, t, 0.12, 8); vienToi(ctx, W, H, 0.35); },
};
