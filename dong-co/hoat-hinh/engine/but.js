// "Cây bút": mọi hình (linh vật, biểu tượng, khung) đều vẽ qua đây.
// Mỗi phong cách chỉ cần khai báo cách tô và cách vẽ nét, cùng một hình sẽ ra
// phẳng / sáp màu / phấn / neon / màu nước / chấm tram... mà không phải vẽ lại.
import { rng, bam, nhieu, rgba, tron } from './lib.js';

// ---------- dựng hình thành dãy điểm ----------
export const H = {
  elip(cx, cy, rx, ry, n = 48) {
    const p = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      p.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]);
    }
    return p;
  },
  tron(cx, cy, r, n) { return H.elip(cx, cy, r, r, n || Math.max(24, Math.round(r / 2))); },
  chuNhat(x, y, w, h, r = 0, n = 6) {
    r = Math.min(r, w / 2, h / 2);
    if (r <= 0) return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
    const p = [];
    const goc = (cx, cy, a0) => {
      for (let i = 0; i <= n; i++) {
        const a = a0 + (i / n) * (Math.PI / 2);
        p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);
      }
    };
    goc(x + w - r, y + r, -Math.PI / 2);
    goc(x + w - r, y + h - r, 0);
    goc(x + r, y + h - r, Math.PI / 2);
    goc(x + r, y + r, Math.PI);
    return p;
  },
  cong(p0, p1, p2, p3, n = 16) {
    const p = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n, u = 1 - t;
      p.push([
        u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
        u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
      ]);
    }
    return p;
  },
  // đa giác bo góc (cho mái nhà, ngôi sao...)
  daGiac(pts, r = 0, n = 5) {
    if (r <= 0) return pts.map((q) => [...q]);
    const out = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[(i - 1 + pts.length) % pts.length], b = pts[i], c = pts[(i + 1) % pts.length];
      const d1 = Math.hypot(a[0] - b[0], a[1] - b[1]), d2 = Math.hypot(c[0] - b[0], c[1] - b[1]);
      const rr = Math.min(r, d1 / 2, d2 / 2);
      const p1 = [b[0] + ((a[0] - b[0]) / d1) * rr, b[1] + ((a[1] - b[1]) / d1) * rr];
      const p2 = [b[0] + ((c[0] - b[0]) / d2) * rr, b[1] + ((c[1] - b[1]) / d2) * rr];
      for (let k = 0; k <= n; k++) {
        const t = k / n, u = 1 - t;
        out.push([u * u * p1[0] + 2 * u * t * b[0] + t * t * p2[0], u * u * p1[1] + 2 * u * t * b[1] + t * t * p2[1]]);
      }
    }
    return out;
  },
  sao(cx, cy, r1, r2, k = 5, quay = -Math.PI / 2) {
    const p = [];
    for (let i = 0; i < k * 2; i++) {
      const r = i % 2 ? r2 : r1, a = quay + (i / (k * 2)) * Math.PI * 2;
      p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);
    }
    return p;
  },
};

// làm mịn: chia nhỏ cạnh dài để nét rung trông như vẽ tay
function chiaNho(pts, kin, buoc = 18) {
  const out = [];
  const n = kin ? pts.length : pts.length - 1;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % pts.length];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const k = Math.max(1, Math.ceil(d / buoc));
    for (let j = 0; j < k; j++) out.push([a[0] + ((b[0] - a[0]) * j) / k, a[1] + ((b[1] - a[1]) * j) / k]);
  }
  if (!kin) out.push(pts[pts.length - 1]);
  return out;
}

function duongDi(pts, kin) {
  const p = new Path2D();
  p.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) p.lineTo(pts[i][0], pts[i][1]);
  if (kin) p.closePath();
  return p;
}

export class But {
  // kieu = phong cách; t = giây hiện tại
  constructor(ctx, kieu, t) {
    this.ctx = ctx;
    this.k = kieu;
    this.o = { net: 8, rung: 0, soi: 0, to: 'phang', ve: 'tron', bong: null, ...(kieu.but || {}) };
    this.t = t;
    this.nhip = this.o.soi ? Math.floor(t * this.o.soi) : 0; // "sôi nét" kiểu hoạt hình vẽ tay
    this.tile = 1; // tỉ lệ hiện tại (để nét không phình khi phóng to)
  }
  mau(vaiTro) {
    if (!vaiTro) return null;
    if (vaiTro[0] === '#' || vaiTro.startsWith('rgb')) return vaiTro;
    return this.k.mau[vaiTro] || vaiTro;
  }
  _rung(pts, id, kin) {
    const A = this.o.rung;
    if (!A) return pts;
    const s = chiaNho(pts, kin);
    const seed = bam(id, this.nhip) * 1000;
    return s.map(([x, y], i) => [x + nhieu(i * 0.35, seed) * A, y + nhieu(i * 0.35, seed + 77) * A]);
  }

  // Vẽ một hình kín hoặc hở.
  // o: { to: vai trò màu tô, net: vai trò màu nét (false = không nét), kin, id, rong, mo (độ mờ), kieuTo }
  hinh(pts, o = {}) {
    if (!(this.tile > 0.002)) return null;
    const ctx = this.ctx, kin = o.kin !== false;
    const id = o.id || 'h' + pts.length + Math.round(pts[0][0]) + Math.round(pts[0][1]);
    const p = this._rung(pts, id, kin);
    const path = duongDi(p, kin);
    const to = this.mau(o.to);
    const net = o.net === false ? null : (this.o.netTheoTo && to && !o.net ? to : this.mau(o.net || 'net'));
    const rong = (o.rong ?? this.o.net) / this.tile;
    ctx.save();
    if (o.mo != null) ctx.globalAlpha *= o.mo;
    if (to && kin) {
      const bong = o.bong === false ? null : this.o.bong;
      if (bong) {
        ctx.save();
        ctx.translate(bong.dx / this.tile, bong.dy / this.tile);
        if (bong.mo) {
          ctx.filter = bong.mo ? `blur(${bong.mo}px)` : 'none';
        }
        ctx.fillStyle = this.mau(bong.mau);
        ctx.fill(path);
        ctx.restore();
      }
      this._to(path, p, to, o.kieuTo || this.o.to, id);
    }
    if (net && rong > 0) this._net(path, p, net, rong, kin, id, o.ve);
    ctx.restore();
    return path;
  }

  _to(path, pts, mau, kieu, id) {
    const ctx = this.ctx;
    if (!(this.tile > 0.002)) return;
    if (kieu === 'khong') return;
    if (kieu === 'phang' || kieu === 'pixel') {
      ctx.fillStyle = mau;
      ctx.fill(path);
      return;
    }
    // khung bao để tô hoa văn
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const [x, y] of pts) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    const r = rng(Math.floor(bam(id, this.nhip) * 1e9));
    ctx.save();
    ctx.clip(path);
    if (kieu === 'sap') {
      // sáp màu: nền nhạt + nhiều nét chéo đè lên
      ctx.fillStyle = rgba(mau, 0.45); ctx.fill(path);
      ctx.strokeStyle = mau; ctx.lineCap = 'round';
      const s = 11 / this.tile;
      for (let d = x0 - (y1 - y0); d < x1; d += s) {
        ctx.globalAlpha = 0.55 + r() * 0.35;
        ctx.lineWidth = (5 + r() * 5) / this.tile;
        ctx.beginPath();
        ctx.moveTo(d + r() * 6, y1 + 4);
        ctx.lineTo(d + (y1 - y0) + r() * 6, y0 - 4);
        ctx.stroke();
      }
    } else if (kieu === 'gach' || kieu === 'phan') {
      // gạch chéo (bảng phấn / bản vẽ)
      ctx.fillStyle = rgba(mau, kieu === 'phan' ? 0.18 : 0.12); ctx.fill(path);
      ctx.strokeStyle = mau; ctx.lineCap = 'round';
      const s = (kieu === 'phan' ? 16 : 14) / this.tile;
      ctx.lineWidth = (kieu === 'phan' ? 4 : 2.5) / this.tile;
      for (let d = x0 - (y1 - y0); d < x1; d += s) {
        ctx.globalAlpha = kieu === 'phan' ? 0.35 + r() * 0.4 : 0.6;
        ctx.beginPath(); ctx.moveTo(d, y1); ctx.lineTo(d + (y1 - y0), y0); ctx.stroke();
      }
    } else if (kieu === 'cham') {
      // chấm tram kiểu truyện tranh
      ctx.fillStyle = mau; ctx.fill(path);
      ctx.fillStyle = 'rgba(0,0,0,0.16)';
      const s = 16 / this.tile;
      for (let y = y0; y < y1; y += s) for (let x = x0 + ((Math.round((y - y0) / s) % 2) * s) / 2; x < x1; x += s) {
        ctx.beginPath(); ctx.arc(x, y, s * 0.28, 0, 7); ctx.fill();
      }
      ctx.fillStyle = 'rgba(255,255,255,0.35)';
      ctx.beginPath(); ctx.ellipse(x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.25, (x1 - x0) * 0.18, (y1 - y0) * 0.1, -0.5, 0, 7); ctx.fill();
    } else if (kieu === 'mau-nuoc') {
      // màu nước: nhiều lớp loang, mép đậm hơn
      ctx.restore(); ctx.save();
      for (let i = 0; i < 3; i++) {
        ctx.save();
        ctx.translate((r() - 0.5) * 10 / this.tile, (r() - 0.5) * 10 / this.tile);
        ctx.fillStyle = rgba(mau, 0.38);
        ctx.fill(path);
        ctx.restore();
      }
      ctx.strokeStyle = rgba(tron(mau, '#000000', 0.25), 0.35);
      ctx.lineWidth = 5 / this.tile; ctx.stroke(path);
      ctx.clip(path);
      ctx.fillStyle = 'rgba(255,255,255,0.22)';
      ctx.beginPath(); ctx.ellipse(x0 + (x1 - x0) * 0.35, y0 + (y1 - y0) * 0.3, (x1 - x0) * 0.25, (y1 - y0) * 0.18, 0.3, 0, 7); ctx.fill();
    } else if (kieu === 'giay') {
      // giấy: phẳng + vân giấy + bóng trong mép
      ctx.fillStyle = mau; ctx.fill(path);
      ctx.globalAlpha = 0.08; ctx.fillStyle = '#000';
      for (let i = 0; i < 40; i++) { ctx.fillRect(x0 + r() * (x1 - x0), y0 + r() * (y1 - y0), 2 / this.tile, (8 + r() * 20) / this.tile); }
      ctx.globalAlpha = 1;
      ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 6 / this.tile; ctx.stroke(path);
    } else if (kieu === 'bong-sang') {
      // tô loang sáng (neon, sơn mài): đậm ở tâm nhạt ra mép
      const g = ctx.createRadialGradient((x0 + x1) / 2, (y0 + y1) / 2, 0, (x0 + x1) / 2, (y0 + y1) / 2, Math.max(x1 - x0, y1 - y0) * 0.7);
      g.addColorStop(0, rgba(mau, 0.5)); g.addColorStop(1, rgba(mau, 0.08));
      ctx.fillStyle = g; ctx.fill(path);
    } else if (kieu === 'but-da') {
      // bút dạ quang: tô lệch, không kín
      ctx.restore(); ctx.save();
      ctx.translate(7 / this.tile, 6 / this.tile);
      ctx.fillStyle = rgba(mau, 0.7); ctx.fill(path);
    } else {
      ctx.fillStyle = mau; ctx.fill(path);
    }
    ctx.restore();
  }

  _net(path, pts, mau, rong, kin, id, ve) {
    const ctx = this.ctx;
    ve = ve || this.o.ve;
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    if (ve === 'sang') {
      ctx.save();
      ctx.shadowColor = mau; ctx.shadowBlur = 28;
      ctx.strokeStyle = mau; ctx.lineWidth = rong * 1.4; ctx.stroke(path);
      ctx.shadowBlur = 10; ctx.stroke(path);
      ctx.shadowBlur = 0; ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = rong * 0.4; ctx.stroke(path);
      ctx.restore();
    } else if (ve === 'phan' || ve === 'sap') {
      const r = rng(Math.floor(bam(id, this.nhip, 'n') * 1e9));
      for (let k = 0; k < 3; k++) {
        ctx.save();
        ctx.globalAlpha *= ve === 'phan' ? 0.5 : 0.6;
        ctx.translate((r() - 0.5) * 3, (r() - 0.5) * 3);
        ctx.setLineDash(ve === 'phan' ? [18 + r() * 30, 3 + r() * 6] : []);
        ctx.strokeStyle = mau; ctx.lineWidth = rong * (0.6 + r() * 0.4);
        ctx.stroke(path);
        ctx.restore();
      }
    } else if (ve === 'muc') {
      // mực: nét đậm + viền mảnh lệch
      ctx.strokeStyle = mau; ctx.lineWidth = rong; ctx.stroke(path);
      ctx.save(); ctx.translate(2, 2); ctx.lineWidth = rong * 0.35; ctx.stroke(path); ctx.restore();
    } else {
      ctx.strokeStyle = mau; ctx.lineWidth = rong; ctx.stroke(path);
    }
  }

  // Nét dày như tay chân: vẽ viền rồi lõi
  chi(pts, rong, vaiTro, id = 'chi') {
    const ctx = this.ctx;
    const p = this._rung(pts, id, false);
    const path = duongDi(p, false);
    const net = this.mau('net'), to = this.mau(vaiTro);
    ctx.save();
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const coNet = this.o.net > 0 && this.o.to !== 'khong';
    if (this.o.ve === 'sang' || this.o.to === 'khong' || this.o.to === 'gach' || this.o.to === 'phan') {
      // phong cách chỉ có nét: vẽ ống rỗng (viền ngoài rồi lõi màu nền)
      const w = (this.o.net || 6) / this.tile;
      this._net(path, p, this.o.ve === 'sang' ? to : net, rong + w * 2, false, id);
      ctx.strokeStyle = this.mau('nen'); ctx.lineWidth = rong; ctx.stroke(path);
      ctx.restore();
      return;
    }
    if (coNet) { ctx.strokeStyle = net; ctx.lineWidth = rong + (this.o.net * 2) / this.tile; ctx.stroke(path); }
    ctx.strokeStyle = to; ctx.lineWidth = rong; ctx.stroke(path);
    ctx.restore();
  }

  // đường kẻ mảnh (mắt nhắm, miệng cười, tia sáng)
  duong(pts, vaiTro = 'net', rong, id = 'd') {
    const p = this._rung(pts, id, false);
    this._net(duongDi(p, false), p, this.mau(vaiTro), (rong ?? this.o.net) / this.tile, false, id);
  }
}
