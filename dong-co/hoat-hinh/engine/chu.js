// Chữ: ngắt dòng tiếng Việt, tự co cỡ cho vừa khung, vẽ theo phong cách.
import { em, clamp, doan, rgba } from './lib.js';

export function font(kieu, vai, co) {
  const p = kieu.phong || {};
  const ten = vai === 'tieu-de' ? p.tieuDe || 'BVP' : p.than || p.tieuDe || 'BVP';
  const nang = vai === 'tieu-de' ? p.nang || 800 : p.nangThan || 600;
  return `${nang} ${co}px '${ten}', 'BVP', sans-serif`;
}

export function ngatDong(ctx, chu, rongToiDa) {
  const dong = [];
  for (const doan of String(chu).split('\n')) {
    const tu = doan.split(/\s+/).filter(Boolean);
    let cur = '';
    for (const w of tu) {
      const thu = cur ? cur + ' ' + w : w;
      if (ctx.measureText(thu).width <= rongToiDa || !cur) cur = thu;
      else { dong.push(cur); cur = w; }
    }
    if (cur) dong.push(cur);
  }
  return dong;
}

// Tìm cỡ chữ lớn nhất để vừa (rộng, tối đa n dòng)
export function vuaKhung(ctx, kieu, vai, chu, rong, coMax, coMin, soDong = 3) {
  let co = coMax;
  for (; co >= coMin; co -= 4) {
    ctx.font = font(kieu, vai, co);
    const d = ngatDong(ctx, chu, rong);
    if (d.length <= soDong && d.every((x) => ctx.measureText(x).width <= rong)) return { co, dong: d };
  }
  ctx.font = font(kieu, vai, coMin);
  return { co: coMin, dong: ngatDong(ctx, chu, rong) };
}

// Vẽ khối chữ. o: { x, y (tâm dòng đầu), canh: 'center'|'left', mau, vai, co, dong, hienTu (0..1 hiện dần từng chữ), nay (0..1 nảy vào), giuaDong }
export function veChu(ctx, kieu, o) {
  const st = { vien: 0, vienMau: '#000', bong: null, sang: null, ...(kieu.chu || {}) };
  const co = o.co, cao = co * (o.giuaDong || 1.18);
  ctx.save();
  ctx.font = font(kieu, o.vai || 'tieu-de', co);
  ctx.textAlign = o.canh || 'center';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  const mau = kieu.mau[o.mau] || o.mau || kieu.mau.chu;
  const tongTu = o.dong.reduce((n, d) => n + d.split(' ').length, 0);
  let demTu = 0;
  o.dong.forEach((dong, i) => {
    const y = o.y + i * cao;
    const tu = dong.split(' ');
    // hiện từng chữ: tính bề rộng để đặt vị trí từng từ
    const hien = o.hienTu == null ? 1 : o.hienTu;
    if (hien >= 1 && !o.nhanTu) {
      veMotDong(ctx, st, kieu, dong, o.x, y, mau, co, i, o.mauNhan);
      demTu += tu.length;
      return;
    }
    const rongDong = ctx.measureText(dong).width;
    let x = o.canh === 'left' ? o.x : o.x - rongDong / 2;
    ctx.textAlign = 'left';
    for (const w of tu) {
      const k = clamp(hien * tongTu - demTu);
      const ww = ctx.measureText(w + ' ').width;
      if (k > 0) {
        ctx.save();
        const s = em.nay(k);
        ctx.translate(x + ww / 2, y);
        ctx.scale(s, s);
        ctx.globalAlpha *= clamp(k * 2);
        const nhan = o.nhanTu && o.nhanTu.includes(demTu);
        veMotDong(ctx, st, kieu, w, -ww / 2, 0, nhan ? kieu.mau[o.mauNhan || 'nhan'] : mau, co, i);
        ctx.restore();
      }
      x += ww;
      demTu++;
    }
    ctx.textAlign = o.canh || 'center';
  });
  ctx.restore();
  return o.dong.length * cao;
}

function veMotDong(ctx, st, kieu, s, x, y, mau, co) {
  if (kieu.veChu) return kieu.veChu(ctx, s, x, y, mau, co, st);
  if (st.bong) {
    ctx.save();
    ctx.fillStyle = kieu.mau[st.bong.mau] || st.bong.mau;
    if (st.vien) { ctx.strokeStyle = ctx.fillStyle; ctx.lineWidth = st.vien * 2; ctx.strokeText(s, x + st.bong.dx, y + st.bong.dy); }
    ctx.fillText(s, x + st.bong.dx, y + st.bong.dy);
    ctx.restore();
  }
  if (st.vien) {
    ctx.strokeStyle = kieu.mau[st.vienMau] || st.vienMau;
    ctx.lineWidth = st.vien * 2;
    ctx.strokeText(s, x, y);
  }
  if (st.sang) {
    ctx.save();
    ctx.shadowColor = mau; ctx.shadowBlur = st.sang;
    ctx.fillStyle = mau; ctx.fillText(s, x, y);
    ctx.restore();
  }
  ctx.fillStyle = mau;
  ctx.fillText(s, x, y);
}

// Phụ đề karaoke: tô sáng dần theo tiến độ câu đọc
export function vePhuDe(ctx, kieu, chu, tienDo, W, yTam) {
  ctx.save();
  const co = 50;
  ctx.font = font(kieu, 'than', co);
  const dong = ngatDong(ctx, chu, W - 220).slice(0, 3);
  const cao = co * 1.25;
  const tong = dong.join(' ').length;
  let dem = 0;
  const y0 = yTam - ((dong.length - 1) * cao) / 2;
  const nenPd = kieu.phuDe || { nen: 'rgba(0,0,0,0.55)', chu: '#FFFFFF', sang: '#FFE45C' };
  const rongMax = Math.max(...dong.map((d) => ctx.measureText(d).width));
  ctx.fillStyle = nenPd.nen;
  const pad = 26;
  const r = 24, bx = W / 2 - rongMax / 2 - pad, by = y0 - cao / 2 - 12, bw = rongMax + pad * 2, bh = dong.length * cao + 24;
  ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, r); ctx.fill();
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  dong.forEach((d, i) => {
    let x = W / 2 - ctx.measureText(d).width / 2;
    const y = y0 + i * cao;
    for (const w of d.split(' ')) {
      const xong = (dem + w.length) / tong <= tienDo + 0.02;
      ctx.fillStyle = xong ? nenPd.sang : nenPd.chu;
      ctx.fillText(w, x, y);
      x += ctx.measureText(w + ' ').width;
      dem += w.length + 1;
    }
  });
  ctx.restore();
}
