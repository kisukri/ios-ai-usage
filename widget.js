const API = "https://your.domain/YOUR_SECRET/usage.json"
const STALE = 60
const OFF_X = 0, OFF_Y = 0
const FRAMES = { 2622: [1032, 486, 87, 261, 873, 1485] }

const dyn = (light, dark, a = 1) => Color.dynamic(new Color(light, a), new Color(dark, a))
const FG = dyn("#000000", "#FFFFFF")
const SUB = dyn("#6E6E73", "#8E8E93")
const TRACK = dyn("#E5E5EA", "#3A3A3C")
const YELLOW = dyn("#B25F00", "#FFD60A")
const RED = dyn("#D70015", "#FF453A")
const CARD = dyn("#FFFFFF", "#1C1C1E", 0.92)
const BASE = dyn("#F2F2F7", "#000000")

const LOGO_OPENAI = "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"
const LOGO_CLAUDE = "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"

const PROV = [
  { id: "codex", name: "Codex", color: dyn("#0A84FF", "#64D2FF"), logo: LOGO_OPENAI, tint: FG },
  { id: "claude", name: "Claude", color: dyn("#D97757", "#FF9F6E"), logo: LOGO_CLAUDE },
]

const fm = FileManager.local()
const CACHE = fm.joinPath(fm.documentsDirectory(), "ai-usage-cache.json")
const BG = fm.joinPath(fm.documentsDirectory(), "ai-usage-bg.jpg")

async function load() {
  let err
  try {
    const req = new Request(API)
    req.timeoutInterval = 15
    const txt = await req.loadString()
    const code = req.response ? req.response.statusCode : "?"
    let d
    try { d = JSON.parse(txt) } catch (e) { throw new Error(`HTTP ${code}: JSONではありません`) }
    if (!d || !d.providers) throw new Error(`HTTP ${code}: 形式が違います`)
    try { fm.writeString(CACHE, JSON.stringify(d)) } catch (e) {}
    return { d, off: false }
  } catch (e) {
    err = String(e && e.message ? e.message : e)
  }
  try {
    if (fm.fileExists(CACHE)) return { d: JSON.parse(fm.readString(CACHE)), off: true, err }
  } catch (e) {}
  return { d: null, off: true, err }
}

function date(s) {
  if (!s) return null
  const d = new Date(s.replace(/(\.\d{3})\d+/, "$1"))
  return isNaN(d) ? null : d
}

function state(p, off) {
  if (!p) return { kind: "empty", msg: "データなし" }
  if (p.status === "auth_error") return { kind: "bad", msg: "再ログインが必要" }
  if (!p.windows || !p.windows.length) return { kind: "empty", msg: p.note || "データなし" }
  const t = date(p.fetched_at)
  const age = t ? (Date.now() - t) / 60000 : Infinity
  const hm = p.fetched_text || "--:--"
  if (off) return { kind: "stale", msg: `オフライン · 更新 ${hm}` }
  if (p.status !== "ok" || age > STALE) return { kind: "stale", msg: `⚠︎ 更新 ${hm}` }
  return { kind: "ok", msg: p.relogin_text || `更新 ${hm}`, warn: !!p.relogin_text }
}

function left(s) {
  const d = date(s)
  if (!d) return ""
  let x = Math.floor((d - Date.now()) / 1000)
  if (x <= 0) return "まもなく"
  const day = Math.floor(x / 86400); x %= 86400
  const h = Math.floor(x / 3600); x %= 3600
  const m = Math.floor(x / 60)
  return day ? `${day}日${h}時間` : h ? `${h}時間${m}分` : `${m}分`
}

function width() {
  const w = Device.screenSize().width
  return w >= 428 ? 364 : w >= 400 ? 344 : w >= 390 ? 338 : 329
}

function text(s, str, size, color, weight) {
  const t = s.addText(String(str))
  t.font = weight === "bold" ? Font.semiboldSystemFont(size)
    : weight === "medium" ? Font.mediumSystemFont(size)
    : Font.systemFont(size)
  t.textColor = color
  t.lineLimit = 1
  t.minimumScaleFactor = 0.6
  return t
}

function bar(s, pct, w, color) {
  const h = 5
  const t = s.addStack()
  t.size = new Size(w, h)
  t.backgroundColor = TRACK
  t.cornerRadius = h / 2
  const len = Math.max(0, Math.min(w, (w * pct) / 100))
  if (len > 0) {
    const f = t.addStack()
    f.size = new Size(Math.max(len, h), h)
    f.backgroundColor = color
    f.cornerRadius = h / 2
  }
  t.addSpacer()
}

function header(s, pv) {
  const h = s.addStack()
  h.centerAlignContent()
  const logo = h.addImage(Image.fromData(Data.fromBase64String(pv.logo)))
  logo.imageSize = new Size(16, 16)
  if (pv.tint) logo.tintColor = pv.tint
  h.addSpacer(7)
  text(h, pv.name, 15, FG, "bold")
  h.addSpacer()
  text(h, "残り", 11, SUB)
}

function cell(row, w, cw, st, color) {
  const c = row.addStack()
  c.layoutVertically()
  c.size = new Size(cw, 0)
  const live = st.kind === "ok"
  text(c, w.label, 11, SUB)
  c.addSpacer(2)
  if (w.none) {
    const box = c.addStack()
    box.layoutVertically()
    box.size = new Size(cw, 34)
    box.addSpacer()
    text(box, "制限なし", 16, live ? FG : SUB, "medium")
    box.addSpacer(5)
    c.addSpacer(6)
    bar(c, 0, cw, TRACK)
    c.addSpacer(6)
    text(c, "—", 10.5, SUB)
    return
  }
  const n = c.addStack()
  n.bottomAlignContent()
  text(n, w.left_pct, 28, live ? FG : SUB, "medium")
  n.addSpacer(2)
  text(n, "%", 13, SUB)
  c.addSpacer(6)
  bar(c, w.left_pct, cw, !live ? SUB : w.left_pct <= 10 ? RED : color)
  c.addSpacer(6)
  const r = c.addStack()
  r.centerAlignContent()
  const sym = SFSymbol.named("arrow.clockwise")
  sym.applyFont(Font.systemFont(9))
  const icon = r.addImage(sym.image)
  icon.tintColor = SUB
  icon.imageSize = new Size(9, 9)
  r.addSpacer(3)
  text(r, left(w.resets_at) || w.reset_text || "", 10.5, SUB)
}

function card(row, pv, p, st, w, h) {
  const pad = 11, inner = w - pad * 2, gap = 10
  const cd = row.addStack()
  cd.layoutVertically()
  cd.size = new Size(w, h)
  cd.backgroundColor = CARD
  cd.cornerRadius = 20
  cd.setPadding(14, pad, 14, pad)

  header(cd, pv)
  cd.addSpacer()
  const ws = st.kind === "ok" || st.kind === "stale" ? p.windows.slice(0, 2) : []
  if (!ws.length) {
    text(cd, st.msg, 12, st.kind === "bad" ? RED : SUB)
    cd.addSpacer()
    return
  }
  const cells = ws.length === 1 && ws[0].label !== "5時間" ? [{ none: true, label: "5時間" }, ws[0]] : ws
  const r = cd.addStack()
  cells.forEach((x, i) => {
    if (i) r.addSpacer(gap)
    cell(r, x, (inner - gap) / 2, st, pv.color)
  })
  cd.addSpacer()

  const line = cd.addStack()
  line.size = new Size(inner, 0.5)
  line.backgroundColor = TRACK
  cd.addSpacer(7)
  const f = cd.addStack()
  f.bottomAlignContent()
  if (p.renewal_text && !st.warn) {
    text(f, p.renewal_label || "次回請求", 10, SUB)
    f.addSpacer(3)
    text(f, p.renewal_text, 10, st.kind === "ok" ? FG : SUB, "bold")
    if (p.renewal_estimated) {
      f.addSpacer(3)
      text(f, "推定", 10, SUB)
    }
  }
  f.addSpacer()
  f.addSpacer(3)
  text(f, st.msg, 10, st.kind === "bad" ? RED : st.kind === "stale" || st.warn ? YELLOW : SUB)
}

async function build() {
  const w = new ListWidget()
  w.refreshAfterDate = new Date(Date.now() + 15 * 60 * 1000)
  w.setPadding(0, 0, 0, 0)
  if (fm.fileExists(BG)) w.backgroundImage = fm.readImage(BG)
  else w.backgroundColor = BASE

  const { d, off, err } = await load()
  if (!d) {
    w.setPadding(14, 16, 14, 16)
    text(w, "データを取得できません", 13, FG, "bold")
    w.addSpacer(4)
    const m = w.addText(err || "URLとネット接続を確認してください")
    m.font = Font.systemFont(10)
    m.textColor = SUB
    m.lineLimit = 4
    return w
  }
  const W = width(), H = Math.round(W * 486 / 1032), gap = 10
  const row = w.addStack()
  PROV.forEach((pv, i) => {
    if (i) row.addSpacer(gap)
    const p = d.providers[pv.id]
    card(row, pv, p, state(p, off), (W - gap) / 2, H)
  })
  return w
}

async function ask(title, msg, btns, sheet) {
  const a = new Alert()
  a.title = title
  if (msg) a.message = msg
  btns.forEach(b => a.addAction(b))
  a.addCancelAction(btns.length ? "キャンセル" : "OK")
  return sheet ? a.presentSheet() : a.presentAlert()
}

async function setBg() {
  const go = await ask("背景を壁紙に合わせる",
    "1. ホーム画面を長押しして編集モードにする\n2. 一番右の空白ページまでスワイプ\n3. その画面のスクリーンショットを撮る\n\n次に、撮ったスクリーンショットを選んでください。",
    ["スクリーンショットを選ぶ"])
  if (go === -1) return
  const img = await Photos.fromLibrary()
  const fr = FRAMES[img.size.height]
  if (!fr) {
    await ask("この機種には未対応です", `スクリーンショットの高さ: ${img.size.height}px`, [])
    return
  }
  const pos = await ask("ウィジェットの位置", null, ["上", "中央", "下"], true)
  if (pos === -1) return
  const ctx = new DrawContext()
  ctx.size = new Size(fr[0], fr[1])
  ctx.respectScreenScale = false
  ctx.drawImageAtPoint(img, new Point(-(fr[2] + OFF_X), -(fr[3 + pos] + OFF_Y)))
  fm.writeImage(BG, ctx.getImage())
  await ask("設定しました", "壁紙を変えたときは、もう一度設定してください。", [])
}

async function main() {
  if (!config.runsInWidget) {
    const pick = await ask("AI 利用状況", null, ["プレビュー", "背景を壁紙に合わせる", "元の背景に戻す"], true)
    if (pick === -1) return
    if (pick === 1) await setBg()
    if (pick === 2 && fm.fileExists(BG)) fm.remove(BG)
  }
  const w = await build()
  if (config.runsInWidget) Script.setWidget(w)
  else await w.presentMedium()
}

await main()
Script.complete()
