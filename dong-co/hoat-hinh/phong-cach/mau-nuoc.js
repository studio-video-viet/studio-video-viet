// Màu Nước: vệt màu loang mềm, nét mực mảnh, giấy vân thô.
import { rgba, rng } from '../engine/lib.js';
import { tamGiay, phuHat } from '../engine/van.js';

export default {
  id: 'mau-nuoc', ten: 'Màu Nước', moTa: 'Tranh màu nước nhẹ nhàng, hợp chủ đề sống chậm, nhà cửa, cây cối.',
  mau: {
    nen: '#FBF7EF', chu: '#3D405B', chuThe: '#3D405B', chuNhan: '#FFFFFF', net: '#3D405B',
    than: '#F7C873', mai: '#E07A5F', nhan: '#E07A5F', phu: '#81B29A', sang: '#FFFFFF', ma: '#F2A5A0', toi: '#3D405B',
    the: '#FFFFFF', vang: '#F2CC8F', tot: '#81B29A', xau: '#E07A5F',
  },
  phong: { tieuDe: 'Lobster', nang: 400, than: 'Baloo', nangThan: 600 },
  but: { net: 3.5, rung: 1, to: 'mau-nuoc', ve: 'tron' },
  phuDe: { nen: 'rgba(61,64,91,0.82)', chu: '#FFFFFF', sang: '#F2CC8F' },
  chuyen: 'mo',
  nen(ctx, W, H, t) {
    ctx.drawImage(tamGiay(W, H, this.mau.nen, 8, 3000), 0, 0);
    const r = rng(3);
    const ds = ['#81B29A', '#F2CC8F', '#E07A5F', '#A8DADC'];
    for (let k = 0; k < 9; k++) {
      const x = r() * W, y = r() * H, rx = 180 + r() * 260 + Math.sin(t * 0.5 + k) * 12;
      const g = ctx.createRadialGradient(x, y, rx * 0.2, x, y, rx);
      g.addColorStop(0, rgba(ds[k % 4], 0.22)); g.addColorStop(0.85, rgba(ds[k % 4], 0.16)); g.addColorStop(1, rgba(ds[k % 4], 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, rx, rx * (0.7 + r() * 0.4), r() * 3, 0, 7); ctx.fill();
    }
  },
  lopPhu(ctx, W, H, t) { phuHat(ctx, W, H, 0, 0.07, 1, 'multiply'); },
};
