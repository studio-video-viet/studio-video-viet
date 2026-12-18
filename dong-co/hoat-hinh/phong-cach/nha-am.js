// Nhà Ấm: phong cách chủ đạo của kênh. Phẳng, bo tròn, viền nâu đậm, kem + cam ngói + xanh ngọc.
import { rgba } from '../engine/lib.js';

export default {
  id: 'nha-am',
  ten: 'Nhà Ấm',
  moTa: 'Phong cách chủ đạo: phẳng, bo tròn, viền đậm, màu kem ấm.',
  mau: {
    nen: '#FFF3E2', nen2: '#FFE0BD', chu: '#2E2118', chuThe: '#2E2118', chuNhan: '#FFFFFF', net: '#2E2118',
    than: '#FFD37A', mai: '#E8553D', nhan: '#E8553D', phu: '#2FA79A', sang: '#FFFFFF', ma: '#FF9E8C', toi: '#2E2118',
    the: '#FFFFFF', vang: '#FFC93C', tot: '#3DB66B', xau: '#E8553D',
  },
  phong: { tieuDe: 'Baloo', nang: 800, than: 'Baloo', nangThan: 700 },
  but: { net: 9, rung: 0, to: 'phang', ve: 'tron', bong: { dx: 0, dy: 12, mau: 'rgba(46,33,24,0.18)' } },
  chu: { vien: 10, vienMau: '#FFFFFF', bong: { dx: 0, dy: 9, mau: 'rgba(46,33,24,0.25)' } },
  phuDe: { nen: 'rgba(46,33,24,0.82)', chu: '#FFFFFF', sang: '#FFC93C' },
  chuyen: 'truot',
  nen(ctx, W, H, t, canh, i) {
    ctx.fillStyle = i % 2 ? this.mau.nen2 : this.mau.nen;
    ctx.fillRect(0, 0, W, H);
    // chấm bi trôi chậm
    ctx.fillStyle = rgba('#E8553D', 0.07);
    const s = 120, o = (t * 18) % s;
    for (let y = -s; y < H + s; y += s) for (let x = -s; x < W + s; x += s) {
      ctx.beginPath(); ctx.arc(x + o + ((y / s) % 2 ? s / 2 : 0), y + o, 14, 0, 7); ctx.fill();
    }
    // hai mảng tròn lớn
    ctx.fillStyle = rgba('#2FA79A', 0.10);
    ctx.beginPath(); ctx.arc(980, 260 + Math.sin(t * 0.6) * 30, 260, 0, 7); ctx.fill();
    ctx.fillStyle = rgba('#FFC93C', 0.16);
    ctx.beginPath(); ctx.arc(80, 1650 + Math.cos(t * 0.5) * 30, 340, 0, 7); ctx.fill();
  },
};
