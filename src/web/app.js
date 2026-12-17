/* Pyss - Etkilesimli Python Ogrenme & Oyun Arenasi Istemcisi */

const state = {
  dersler: [],
  oyunlar: [],
  buglar: [],
  hizliBasvuru: [],
  ilerleme: null,
  mod: "lesson", // "lesson" | "arena" | "bug" | "speed" | "playground"
  aktifDersId: null,
  aktifOyunId: null,
  aktifBugId: null,
  aktifSekme: "learn", // "learn" | "quiz"
  acikIpucuSayisi: 0,
  acikBossIpucuSayisi: 0,
  acikBugIpucuSayisi: 0,
  aktifRehberKategori: "Tümü",
  ornekDenendi: false,
  quizSecimleri: {},
  quizSonucu: null,
  bossHpDurumu: {},
  sesAcik: true,
  serbestKod: '# Pyss Serbest Kod Alanı\nprint("Merhaba, burada özgürce Python deneyebilirsin!")\n',
  calisiyor: false,
  bekleyenGuncelleme: null,
  izleme: { adimlar: [], indeks: 0 },
  hiz: {
    zorluk: "classic",
    aktif: false,
    kilitli: false,
    oturumId: null,
    sorular: [],
    indeks: 0,
    hp: 100,
    maxHp: 100,
    sure: 60,
    maxSure: 60,
    hasar: 25,
    bonusSn: 2,
    skor: 0,
    dogru: 0,
    yanlis: 0,
    seri: 0,
    enIyiSeri: 0,
    zamanlayici: null,
    gecisZamanlayici: null,
  },
};

const HIZ_ZORLUKLARI = {
  classic: { sure: 60, hasar: 25, bonusSn: 2 },
  hard: { sure: 45, hasar: 34, bonusSn: 1 },
};

const SERBEST_SABLONLAR = {
  hello: 'isim = "Pyss"\nseviye = 1\nprint(f"{isim} ile Python öğreniyorum! Seviye: {seviye}")\n',
  loop: 'sayi = 5\nfor i in range(1, 6):\n    print(f"{sayi} x {i} = {sayi * i}")\n',
  func: 'envanter = {"iksir": 3, "altin": 120}\ndef durum(canta):\n    return f"İksir: {canta.get(\'iksir\', 0)}, Altın: {canta.get(\'altin\', 0)}"\n\nprint(durum(envanter))\n',
  error: '# Bu kodda bilerek bir hata var. Çalıştırıp Türkçe Hata Rehberini gör!\npritn("Merhaba Pyss")\n',
};

const el = {
  workspace: document.getElementById("workspace"),
  sidebar: document.getElementById("sidebar"),
  mobileMenuBtn: document.getElementById("mobileMenuBtn"),
  closeMobileMenuBtn: document.getElementById("closeMobileMenuBtn"),
  mobileBackdrop: document.getElementById("mobileBackdrop"),
  brandHome: document.getElementById("brandHome"),
  levelPill: document.getElementById("levelPill"),
  streakPill: document.getElementById("streakPill"),
  comboPill: document.getElementById("comboPill"),
  xpNumbers: document.getElementById("xpNumbers"),
  xpBarFill: document.getElementById("xpBarFill"),
  bugBtn: document.getElementById("bugBtn"),
  bugCount: document.getElementById("bugCount"),
  cheatBtn: document.getElementById("cheatBtn"),
  sidebarStreakText: document.getElementById("sidebarStreakText"),
  dailyQuestsList: document.getElementById("dailyQuestsList"),
  sidebarBugBtn: document.getElementById("sidebarBugBtn"),
  sidebarBugSub: document.getElementById("sidebarBugSub"),
  speedBtn: document.getElementById("speedBtn"),
  sidebarSpeedBtn: document.getElementById("sidebarSpeedBtn"),
  sidebarSpeedSub: document.getElementById("sidebarSpeedSub"),
  arenaBtn: document.getElementById("arenaBtn"),
  arenaCount: document.getElementById("arenaCount"),
  arenaProgressText: document.getElementById("arenaProgressText"),
  bossSidebarList: document.getElementById("bossSidebarList"),
  badgeCount: document.getElementById("badgeCount"),
  courseProgressText: document.getElementById("courseProgressText"),
  courseBarFill: document.getElementById("courseBarFill"),
  lessonList: document.getElementById("lessonList"),
  lessonView: document.getElementById("lessonView"),
  arenaView: document.getElementById("arenaView"),
  bugView: document.getElementById("bugView"),
  speedView: document.getElementById("speedView"),
  playgroundView: document.getElementById("playgroundView"),
  bugBackBtn: document.getElementById("bugBackBtn"),
  bugSwitcher: document.getElementById("bugSwitcher"),
  bugStageCard: document.getElementById("bugStageCard"),
  bugAvatar: document.getElementById("bugAvatar"),
  bugDiffChip: document.getElementById("bugDiffChip"),
  bugCategoryChip: document.getElementById("bugCategoryChip"),
  bugXpBadge: document.getElementById("bugXpBadge"),
  bugTitle: document.getElementById("bugTitle"),
  bugStory: document.getElementById("bugStory"),
  bugMissionTitle: document.getElementById("bugMissionTitle"),
  bugMissionDesc: document.getElementById("bugMissionDesc"),
  bugHintBtn: document.getElementById("bugHintBtn"),
  bugHintCounter: document.getElementById("bugHintCounter"),
  bugHintsList: document.getElementById("bugHintsList"),
  cheatModal: document.getElementById("cheatModal"),
  closeCheatBtn: document.getElementById("closeCheatBtn"),
  cheatSearchInput: document.getElementById("cheatSearchInput"),
  cheatCats: document.getElementById("cheatCats"),
  cheatGrid: document.getElementById("cheatGrid"),
  codeHighlight: document.getElementById("codeHighlight"),
  stdinInput: document.getElementById("stdinInput"),
  stdinDetails: document.getElementById("stdinDetails"),
  speedLobby: document.getElementById("speedLobby"),
  speedPlaying: document.getElementById("speedPlaying"),
  speedSummary: document.getElementById("speedSummary"),
  speedBestScore: document.getElementById("speedBestScore"),
  speedBestStreak: document.getElementById("speedBestStreak"),
  speedPlayCount: document.getElementById("speedPlayCount"),
  startSpeedBtn: document.getElementById("startSpeedBtn"),
  speedBackBtn: document.getElementById("speedBackBtn"),
  playerHpCard: document.getElementById("playerHpCard"),
  playerHpText: document.getElementById("playerHpText"),
  playerHpFill: document.getElementById("playerHpFill"),
  damageFloat: document.getElementById("damageFloat"),
  speedTimerPill: document.getElementById("speedTimerPill"),
  speedTimerText: document.getElementById("speedTimerText"),
  speedTimeFill: document.getElementById("speedTimeFill"),
  speedScoreText: document.getElementById("speedScoreText"),
  speedStreakText: document.getElementById("speedStreakText"),
  speedQuestionCard: document.getElementById("speedQuestionCard"),
  speedTopicChip: document.getElementById("speedTopicChip"),
  speedQCounter: document.getElementById("speedQCounter"),
  speedQuestionText: document.getElementById("speedQuestionText"),
  speedOptionsGrid: document.getElementById("speedOptionsGrid"),
  speedFeedback: document.getElementById("speedFeedback"),
  stopSpeedBtn: document.getElementById("stopSpeedBtn"),
  speedSummaryIcon: document.getElementById("speedSummaryIcon"),
  speedSummaryTitle: document.getElementById("speedSummaryTitle"),
  speedSummarySubtitle: document.getElementById("speedSummarySubtitle"),
  sumScore: document.getElementById("sumScore"),
  sumAccuracy: document.getElementById("sumAccuracy"),
  sumHp: document.getElementById("sumHp"),
  sumXp: document.getElementById("sumXp"),
  retrySpeedBtn: document.getElementById("retrySpeedBtn"),
  summaryBackBtn: document.getElementById("summaryBackBtn"),
  lessonOrderChip: document.getElementById("lessonOrderChip"),
  lessonLevelChip: document.getElementById("lessonLevelChip"),
  lessonTimeChip: document.getElementById("lessonTimeChip"),
  lessonTitle: document.getElementById("lessonTitle"),
  lessonSubtitle: document.getElementById("lessonSubtitle"),
  tabLearn: document.getElementById("tabLearn"),
  tabQuiz: document.getElementById("tabQuiz"),
  taskTabStatus: document.getElementById("taskTabStatus"),
  quizTabStatus: document.getElementById("quizTabStatus"),
  learnPanel: document.getElementById("learnPanel"),
  quizPanel: document.getElementById("quizPanel"),
  conceptsContainer: document.getElementById("conceptsContainer"),
  exampleCode: document.getElementById("exampleCode"),
  tryExampleBtn: document.getElementById("tryExampleBtn"),
  missionTitle: document.getElementById("missionTitle"),
  missionXpBadge: document.getElementById("missionXpBadge"),
  missionDesc: document.getElementById("missionDesc"),
  hintBtn: document.getElementById("hintBtn"),
  hintCounter: document.getElementById("hintCounter"),
  hintsList: document.getElementById("hintsList"),
  restoreTaskBtn: document.getElementById("restoreTaskBtn"),
  quizXpBadge: document.getElementById("quizXpBadge"),
  quizCountLabel: document.getElementById("quizCountLabel"),
  quizIntroText: document.getElementById("quizIntroText"),
  quizContainer: document.getElementById("quizContainer"),
  submitQuizBtn: document.getElementById("submitQuizBtn"),
  quizResultBox: document.getElementById("quizResultBox"),
  arenaBackBtn: document.getElementById("arenaBackBtn"),
  arenaSwitcher: document.getElementById("arenaSwitcher"),
  bossStageCard: document.getElementById("bossStageCard"),
  bossAvatar: document.getElementById("bossAvatar"),
  bossDiffChip: document.getElementById("bossDiffChip"),
  bossXpBadge: document.getElementById("bossXpBadge"),
  bossName: document.getElementById("bossName"),
  bossProjectTitle: document.getElementById("bossProjectTitle"),
  bossHpLabel: document.getElementById("bossHpLabel"),
  bossHpNumbers: document.getElementById("bossHpNumbers"),
  bossHpFill: document.getElementById("bossHpFill"),
  bossTags: document.getElementById("bossTags"),
  bossStory: document.getElementById("bossStory"),
  bossGoals: document.getElementById("bossGoals"),
  bossHintBtn: document.getElementById("bossHintBtn"),
  bossHintCounter: document.getElementById("bossHintCounter"),
  bossHintsList: document.getElementById("bossHintsList"),
  editorFilename: document.getElementById("editorFilename"),
  lineNumbers: document.getElementById("lineNumbers"),
  codeEditor: document.getElementById("codeEditor"),
  resetCodeBtn: document.getElementById("resetCodeBtn"),
  runCodeBtn: document.getElementById("runCodeBtn"),
  traceCodeBtn: document.getElementById("traceCodeBtn"),
  checkTaskBtn: document.getElementById("checkTaskBtn"),
  execTime: document.getElementById("execTime"),
  consoleBody: document.getElementById("consoleBody"),
  playgroundBtn: document.getElementById("playgroundBtn"),
  backToLessonsBtn: document.getElementById("backToLessonsBtn"),
  badgesBtn: document.getElementById("badgesBtn"),
  badgesModal: document.getElementById("badgesModal"),
  closeBadgesBtn: document.getElementById("closeBadgesBtn"),
  badgesGrid: document.getElementById("badgesGrid"),
  soundToggleBtn: document.getElementById("soundToggleBtn"),
  themeToggleBtn: document.getElementById("themeToggleBtn"),
  appVersionPill: document.getElementById("appVersionPill"),
  checkUpdateBtn: document.getElementById("checkUpdateBtn"),
  menuUpdateDot: document.getElementById("menuUpdateDot"),
  updateBanner: document.getElementById("updateBanner"),
  updateBannerTitle: document.getElementById("updateBannerTitle"),
  updateBannerNotes: document.getElementById("updateBannerNotes"),
  updateBannerApplyBtn: document.getElementById("updateBannerApplyBtn"),
  updateBannerCloseBtn: document.getElementById("updateBannerCloseBtn"),
  reviewSection: document.getElementById("reviewSection"),
  reviewCountText: document.getElementById("reviewCountText"),
  reviewList: document.getElementById("reviewList"),
  exportProgressBtn: document.getElementById("exportProgressBtn"),
  importProgressBtn: document.getElementById("importProgressBtn"),
  importProgressFile: document.getElementById("importProgressFile"),
  quickTokensBar: document.getElementById("quickTokensBar"),
  mobileBottomNav: document.getElementById("mobileBottomNav"),
  mobileDailyQuestsCard: document.getElementById("mobileDailyQuestsCard"),
  mobileDailyQuestsList: document.getElementById("mobileDailyQuestsList"),
  mobileStreakLabel: document.getElementById("mobileStreakLabel"),
  resetProgressBtn: document.getElementById("resetProgressBtn"),
  confettiLayer: document.getElementById("confettiLayer"),
  toastContainer: document.getElementById("toastContainer"),
};

let audioCtx = null;

function oyunSesiCal(tur) {
  if (!state.sesAcik) return;
  try {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) return;
    if (!audioCtx) audioCtx = new AudioContextClass();
    if (audioCtx.state === "suspended") audioCtx.resume();

    const simdi = audioCtx.currentTime;
    const notalar = {
      zafer: [
        [523.25, 0, 0.11, "triangle"],
        [659.25, 0.1, 0.12, "triangle"],
        [783.99, 0.2, 0.2, "triangle"],
      ],
      boss_zafer: [
        [523.25, 0, 0.11, "square"],
        [659.25, 0.1, 0.11, "square"],
        [783.99, 0.2, 0.12, "square"],
        [1046.5, 0.32, 0.32, "triangle"],
      ],
      hasar: [
        [320, 0, 0.08, "sawtooth"],
        [220, 0.07, 0.12, "triangle"],
      ],
      hata: [
        [240, 0, 0.1, "sine"],
        [185, 0.1, 0.14, "sine"],
      ],
    };

    (notalar[tur] || []).forEach(([frekans, gecikme, sure, tip]) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = tip;
      osc.frequency.setValueAtTime(frekans, simdi + gecikme);
      gain.gain.setValueAtTime(0.08, simdi + gecikme);
      gain.gain.exponentialRampToValueAtTime(0.001, simdi + gecikme + sure);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(simdi + gecikme);
      osc.stop(simdi + gecikme + sure);
    });
  } catch {
    // Ses desteklenmiyorsa sessizce devam et
  }
}

function konfetiPatlat(miktar = 36) {
  const renkler = ["#34d399", "#38bdf8", "#f59e0b", "#c084fc", "#fb7185", "#fde047"];
  for (let i = 0; i < miktar; i += 1) {
    const parca = document.createElement("div");
    parca.className = "confetti-piece";
    parca.style.left = `${10 + Math.random() * 80}%`;
    parca.style.background = renkler[i % renkler.length];
    parca.style.setProperty("--dx", `${(Math.random() - 0.5) * 260}px`);
    parca.style.animationDelay = `${Math.random() * 0.25}s`;
    el.confettiLayer.appendChild(parca);
    setTimeout(() => parca.remove(), 2000);
  }
}

function escapeHtml(metin) {
  return String(metin)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function metniBicimlendir(metin) {
  return escapeHtml(metin).replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>');
}

function paragraflariBicimlendir(metin) {
  return String(metin || "")
    .split(/\n{2,}/)
    .map((p) => p.trim())
    .filter(Boolean)
    .map((p) => `<p>${metniBicimlendir(p)}</p>`)
    .join("");
}

function ornegiEditordeDene(kod) {
  if (!kod) return;
  state.ornekDenendi = true;
  el.restoreTaskBtn.classList.remove("hidden");
  el.codeEditor.value = kod;
  satirNumaralariniGuncelle();
  koduCalistirIslemi();
  if (window.innerWidth <= 1120) {
    document.querySelector(".editor-pane")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

function istemciKimligiAl() {
  let kimlik = localStorage.getItem("pyss-client-id");
  if (!kimlik || !/^[A-Za-z0-9_-]{6,48}$/.test(kimlik)) {
    const rastgele = Math.random().toString(36).slice(2, 10) + Date.now().toString(36).slice(-4);
    kimlik = `pyss_${rastgele}`;
    localStorage.setItem("pyss-client-id", kimlik);
  }
  return kimlik;
}

function yereldeYedekle(ilerleme) {
  if (!ilerleme) return;
  try {
    const { rozet_katalogu, ...temiz } = ilerleme;
    localStorage.setItem("pyss-progress-backup", JSON.stringify(temiz));
  } catch {
    // Depolama doluysa sessizce gec
  }
}

function mobilMenuyuDegistir() {
  if (window.innerWidth <= 820) {
    const acik = el.sidebar?.classList.toggle("mobile-open");
    el.mobileBackdrop?.classList.toggle("hidden", !acik);
    document.body.style.overflow = acik ? "hidden" : "";
  } else {
    el.workspace?.classList.toggle("sidebar-collapsed");
  }
}

function mobilMenuyuKapat() {
  el.sidebar?.classList.remove("mobile-open");
  el.mobileBackdrop?.classList.add("hidden");
  document.body.style.overflow = "";
}

function yerelTarihAl() {
  const simdi = new Date();
  const yil = simdi.getFullYear();
  const ay = String(simdi.getMonth() + 1).padStart(2, "0");
  const gun = String(simdi.getDate()).padStart(2, "0");
  return `${yil}-${ay}-${gun}`;
}

async function apiIstegi(yol, secenekler = {}) {
  const yanit = await fetch(yol, {
    ...secenekler,
    headers: {
      "Content-Type": "application/json",
      "X-Pyss-Client": istemciKimligiAl(),
      "X-Pyss-Date": yerelTarihAl(),
      ...(secenekler.headers || {}),
    },
  });
  const veri = await yanit.json();
  if (!yanit.ok) {
    throw new Error(veri.hata || "Sunucu hatası oluştu.");
  }
  if (veri.ilerleme) {
    yereldeYedekle(veri.ilerleme);
  }
  return veri;
}

function aktifDersiGetir() {
  return state.dersler.find((d) => d.id === state.aktifDersId) || state.dersler[0];
}

function aktifOyunuGetir() {
  return state.oyunlar.find((o) => o.id === state.aktifOyunId) || state.oyunlar[0];
}

function aktifBuguGetir() {
  return state.buglar.find((b) => b.id === state.aktifBugId) || state.buglar[0];
}

function koduRenklendirHtml(kod) {
  return typeof window.pyssHighlight === "function"
    ? window.pyssHighlight(kod)
    : escapeHtml(kod);
}

function bildirimGoster(mesaj) {
  const kutu = document.createElement("div");
  kutu.className = "toast";
  kutu.textContent = mesaj;
  el.toastContainer.appendChild(kutu);
  setTimeout(() => kutu.remove(), 4200);
}

function satirNumaralariniGuncelle() {
  const kod = el.codeEditor.value;
  const satirSayisi = Math.max(1, kod.split("\n").length);
  const numaralar = [];
  for (let i = 1; i <= satirSayisi; i += 1) {
    numaralar.push(i);
  }
  el.lineNumbers.textContent = numaralar.join("\n");
  if (el.codeHighlight) {
    el.codeHighlight.innerHTML = koduRenklendirHtml(kod);
    el.codeHighlight.scrollTop = el.codeEditor.scrollTop;
    el.codeHighlight.scrollLeft = el.codeEditor.scrollLeft;
  }
}

function tercihleriYukle() {
  const kayitliTema = localStorage.getItem("pyss-theme") || "dark";
  document.documentElement.setAttribute("data-theme", kayitliTema);
  el.themeToggleBtn.textContent = kayitliTema === "dark" ? "☀️" : "🌙";

  const kayitliSes = localStorage.getItem("pyss-sound");
  state.sesAcik = kayitliSes !== "off";
  el.soundToggleBtn.textContent = state.sesAcik ? "🔊" : "🔇";
}

function temaDegistir() {
  const mevcut = document.documentElement.getAttribute("data-theme") || "dark";
  const yeni = mevcut === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", yeni);
  localStorage.setItem("pyss-theme", yeni);
  el.themeToggleBtn.textContent = yeni === "dark" ? "☀️" : "🌙";
}

function sesDegistir() {
  state.sesAcik = !state.sesAcik;
  localStorage.setItem("pyss-sound", state.sesAcik ? "on" : "off");
  el.soundToggleBtn.textContent = state.sesAcik ? "🔊" : "🔇";
  if (state.sesAcik) oyunSesiCal("zafer");
}

function mevcutKoduSakla() {
  if (state.mod === "playground") {
    state.serbestKod = el.codeEditor.value;
  } else if (state.mod === "lesson" && state.aktifDersId && !state.ornekDenendi) {
    state.ilerleme.kayitli_kodlar[state.aktifDersId] = el.codeEditor.value;
  } else if (state.mod === "arena" && state.aktifOyunId) {
    state.ilerleme.kayitli_kodlar[state.aktifOyunId] = el.codeEditor.value;
  } else if (state.mod === "bug" && state.aktifBugId) {
    state.ilerleme.kayitli_kodlar[state.aktifBugId] = el.codeEditor.value;
  }
}

function gorunumuGuncelle() {
  mobilMenuyuKapat();
  if (state.mod !== "speed") {
    hizZamanlayicilariniTemizle();
    state.hiz.aktif = false;
  }
  el.workspace.classList.toggle("speed-mode", state.mod === "speed");
  el.lessonView.classList.toggle("hidden", state.mod !== "lesson");
  el.arenaView.classList.toggle("hidden", state.mod !== "arena");
  el.bugView.classList.toggle("hidden", state.mod !== "bug");
  el.speedView.classList.toggle("hidden", state.mod !== "speed");
  el.playgroundView.classList.toggle("hidden", state.mod !== "playground");

  el.bugBtn.classList.toggle("active-mode", state.mod === "bug");
  el.sidebarBugBtn.classList.toggle("active", state.mod === "bug");
  el.speedBtn.classList.toggle("active-mode", state.mod === "speed");
  el.sidebarSpeedBtn.classList.toggle("active", state.mod === "speed");
  el.arenaBtn.classList.toggle("active-mode", state.mod === "arena");
  el.playgroundBtn.classList.toggle("active-mode", state.mod === "playground");

  el.checkTaskBtn.classList.toggle("hidden", state.mod === "playground" || state.mod === "speed");
  el.checkTaskBtn.classList.remove("btn-boss-attack", "btn-bug-fix");
  if (state.mod === "arena") {
    el.checkTaskBtn.textContent = "⚔️ Boss'a Saldır";
    el.checkTaskBtn.classList.add("btn-boss-attack");
  } else if (state.mod === "bug") {
    el.checkTaskBtn.textContent = "🐛 Hatayı Düzelt & Test Et";
    el.checkTaskBtn.classList.add("btn-bug-fix");
  } else {
    el.checkTaskBtn.textContent = "✓ Görevi Kontrol Et";
  }
}

function ustCubuguCiz() {
  const il = state.ilerleme;
  if (!il) return;

  el.levelPill.textContent = `Seviye ${il.seviye} · ${il.unvan}`;
  el.xpNumbers.textContent = `${il.xp} XP (${il.mevcut_seviye_xp}/${il.sonraki_seviye_xp})`;
  const yuzde = Math.min(100, Math.round((il.mevcut_seviye_xp / il.sonraki_seviye_xp) * 100));
  el.xpBarFill.style.width = `${yuzde}%`;

  const kombo = Number(il.kombo || 0);
  if (kombo >= 2) {
    el.comboPill.textContent = `🔥 x${kombo} Kombo`;
    el.comboPill.classList.remove("hidden");
  } else {
    el.comboPill.classList.add("hidden");
  }

  const toplamRozet = (il.rozet_katalogu || []).length;
  el.badgeCount.textContent = `${il.rozetler.length}/${toplamRozet}`;

  const bitenDers = il.tamamlanan_dersler.length;
  const toplamDers = il.toplam_ders_sayisi || state.dersler.length;
  el.courseProgressText.textContent = `${bitenDers} / ${toplamDers} Ders`;
  el.courseBarFill.style.width = `${toplamDers ? Math.round((bitenDers / toplamDers) * 100) : 0}%`;

  const bitenBoss = (il.tamamlanan_oyunlar || []).length;
  const toplamBoss = il.toplam_oyun_sayisi || state.oyunlar.length;
  el.arenaCount.textContent = `${bitenBoss}/${toplamBoss}`;
  el.arenaProgressText.textContent = `${bitenBoss} / ${toplamBoss} Boss`;
  el.sidebarSpeedSub.textContent = `Rekor: ${il.hiz_rekor_skor || 0} Puan`;

  const bitenBug = (il.tamamlanan_buglar || []).length;
  const toplamBug = il.toplam_bug_sayisi || state.buglar.length;
  el.bugCount.textContent = `${bitenBug}/${toplamBug}`;
  el.sidebarBugSub.textContent = `${bitenBug} / ${toplamBug} Bug`;

  const seri = Number(il.gunluk_seri || 0);
  el.streakPill.textContent = `🔥 ${seri} Gün`;
  el.sidebarStreakText.textContent = `${seri} Gün Seri`;

  gunlukGorevleriCiz();
}

function gunlukGorevleriCiz() {
  const gorevler = state.ilerleme?.gunluk_gorevler || [];
  el.dailyQuestsList.innerHTML = gorevler
    .map((g) => {
      const yuzde = Math.min(100, Math.round((g.mevcut / Math.max(1, g.hedef)) * 100));
      return `
        <div class="dq-item ${g.tamamlandi ? "done" : ""}">
          <div class="dq-row">
            <span>${g.tamamlandi ? "✅" : "🎯"} ${escapeHtml(g.baslik)}</span>
            <span class="dq-xp">${g.tamamlandi ? "Bitti" : `+${g.xp} XP`}</span>
          </div>
          <div class="dq-bar-track">
            <div class="dq-bar-fill" style="width: ${yuzde}%"></div>
          </div>
        </div>
      `;
    })
    .join("");

  if (el.mobileStreakLabel) {
    el.mobileStreakLabel.textContent = `(${il.gunluk_seri || 0} Gün Seri)`;
  }
  if (el.mobileDailyQuestsList) {
    el.mobileDailyQuestsList.innerHTML = gorevler
      .map(
        (g) => `
        <div class="mobile-dq-row ${g.tamamlandi ? "done" : ""}">
          <span class="mobile-dq-check">${g.tamamlandi ? "☑" : "☐"}</span>
          <span class="mobile-dq-title">${escapeHtml(g.baslik)}</span>
          <span class="mobile-dq-xp">+${g.xp} XP</span>
        </div>
      `
      )
      .join("");
  }
}

function yanMenuyuCiz() {
  const il = state.ilerleme;

  // Aralikli tekrar (Spaced Repetition) onerileri
  if (el.reviewSection && el.reviewList) {
    const oneriler = il.tekrar_onerileri || [];
    el.reviewSection.classList.toggle("hidden", oneriler.length === 0);
    if (el.reviewCountText) el.reviewCountText.textContent = `${oneriler.length} Ders`;
    el.reviewList.innerHTML = oneriler
      .map((o) => {
        const ders = state.dersler.find((d) => d.id === o.ders_id);
        if (!ders) return "";
        return `
          <button class="review-item-btn" data-review-ders="${escapeHtml(ders.id)}" type="button">
            <span>🔁 Ders ${ders.sira}: ${escapeHtml(ders.baslik)}</span>
            <span class="review-meta">${o.aralik_gun}g</span>
          </button>
        `;
      })
      .join("");
    el.reviewList.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        dersSec(btn.getAttribute("data-review-ders"));
        mobilMenuyuKapat();
      });
    });
  }

  // Boss listesi
  el.bossSidebarList.innerHTML = "";
  state.oyunlar.forEach((oyun) => {
    const yenildi = (il.tamamlanan_oyunlar || []).includes(oyun.id);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "boss-mini-btn";
    if (state.mod === "arena" && state.aktifOyunId === oyun.id) btn.classList.add("active");
    if (yenildi) btn.classList.add("defeated");

    btn.innerHTML = `
      <span class="boss-mini-icon">${yenildi ? "🏆" : oyun.boss_ikon}</span>
      <span class="boss-mini-text">
        <span class="boss-mini-name">${escapeHtml(oyun.boss_adi)}</span>
        <span class="boss-mini-sub">${yenildi ? "Yenildi ✓" : `+${oyun.xp_odulu} XP · ${oyun.max_hp} HP`}</span>
      </span>
    `;
    btn.addEventListener("click", () => oyunSec(oyun.id));
    el.bossSidebarList.appendChild(btn);
  });

  // Ders listesi
  el.lessonList.innerHTML = "";
  state.dersler.forEach((ders) => {
    const gorevBitti = il.tamamlanan_gorevler.includes(ders.id);
    const quizBitti = il.tamamlanan_quizler.includes(ders.id);
    const dersBitti = il.tamamlanan_dersler.includes(ders.id);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "lesson-item";
    if (state.mod === "lesson" && ders.id === state.aktifDersId) btn.classList.add("active");
    if (dersBitti) btn.classList.add("done");

    btn.innerHTML = `
      <span class="lesson-node">${dersBitti ? "✓" : ders.sira}</span>
      <span class="lesson-item-body">
        <span class="lesson-item-title">${escapeHtml(ders.baslik)}</span>
        <span class="lesson-item-pills">
          <span class="mini-pill ${gorevBitti ? "ok" : ""}">Kod ${gorevBitti ? "✓" : ""}</span>
          <span class="mini-pill ${quizBitti ? "ok" : ""}">Quiz ${quizBitti ? "✓" : ""}</span>
        </span>
      </span>
    `;

    btn.addEventListener("click", () => dersSec(ders.id));
    el.lessonList.appendChild(btn);
  });
}

function dersSec(dersId) {
  mevcutKoduSakla();
  state.mod = "lesson";
  state.aktifDersId = dersId;
  state.aktifSekme = "learn";
  state.acikIpucuSayisi = 0;
  state.ornekDenendi = false;
  state.quizSecimleri = {};
  state.quizSonucu = null;

  const ders = aktifDersiGetir();
  if (!ders) return;

  gorunumuGuncelle();
  const kayitliKod = state.ilerleme.kayitli_kodlar?.[ders.id];
  el.codeEditor.value = kayitliKod !== undefined ? kayitliKod : ders.gorev.baslangic_kodu;
  satirNumaralariniGuncelle();

  el.editorFilename.textContent = `ders_${ders.sira}.py`;
  el.execTime.textContent = "";
  el.consoleBody.innerHTML = `
    <div class="console-empty">
      Kodunu yazıp <strong>Çalıştır</strong> veya <strong>Görevi Kontrol Et</strong> butonuna bas.
    </div>
  `;

  dersIceriginiCiz();
  yanMenuyuCiz();
}

function oyunSec(oyunId) {
  mevcutKoduSakla();
  state.mod = "arena";
  state.aktifOyunId = oyunId || state.oyunlar[0]?.id;
  state.acikBossIpucuSayisi = 0;

  const oyun = aktifOyunuGetir();
  if (!oyun) return;

  gorunumuGuncelle();
  const kayitliKod = state.ilerleme.kayitli_kodlar?.[oyun.id];
  el.codeEditor.value = kayitliKod !== undefined ? kayitliKod : oyun.gorev.baslangic_kodu;
  satirNumaralariniGuncelle();

  el.editorFilename.textContent = `boss_${oyun.sira}.py`;
  el.execTime.textContent = "";
  el.consoleBody.innerHTML = `
    <div class="console-empty">
      Kodunu tamamla ve <strong>⚔️ Boss'a Saldır</strong> butonuna basarak <strong>${escapeHtml(oyun.boss_adi)}</strong> ile savaş!
    </div>
  `;

  arenaIceriginiCiz();
  yanMenuyuCiz();
}

function serbestModuAc() {
  mevcutKoduSakla();
  state.mod = "playground";
  gorunumuGuncelle();
  el.editorFilename.textContent = "serbest_alan.py";
  el.codeEditor.value = state.serbestKod;
  satirNumaralariniGuncelle();
  yanMenuyuCiz();
}

/* ===== Bug Avi Modu ===== */
function bugSec(bugId) {
  mevcutKoduSakla();
  state.mod = "bug";
  state.aktifBugId = bugId || state.buglar[0]?.id;
  state.acikBugIpucuSayisi = 0;

  const bug = aktifBuguGetir();
  if (!bug) return;

  gorunumuGuncelle();
  const kayitliKod = state.ilerleme.kayitli_kodlar?.[bug.id];
  el.codeEditor.value = kayitliKod !== undefined ? kayitliKod : bug.gorev.baslangic_kodu;
  satirNumaralariniGuncelle();

  el.editorFilename.textContent = `bug_${bug.sira}.py`;
  el.execTime.textContent = "";
  el.consoleBody.innerHTML = `
    <div class="console-empty">
      Koddaki hatayı bul, düzelt ve <strong>🐛 Hatayı Düzelt &amp; Test Et</strong> butonuna bas!
    </div>
  `;

  bugIceriginiCiz();
  yanMenuyuCiz();
}

function bugIceriginiCiz() {
  const bug = aktifBuguGetir();
  if (!bug) return;
  const cozuldu = (state.ilerleme.tamamlanan_buglar || []).includes(bug.id);

  el.bugSwitcher.innerHTML = state.buglar
    .map((b) => {
      const bitti = (state.ilerleme.tamamlanan_buglar || []).includes(b.id);
      const aktif = b.id === bug.id;
      return `
        <button class="btn btn-xs ${aktif ? "btn-bug active-mode" : "btn-ghost"}" data-bug-id="${escapeHtml(b.id)}" type="button">
          ${bitti ? "✅" : "🐛"} #${b.sira}
        </button>
      `;
    })
    .join("");

  el.bugSwitcher.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => bugSec(btn.getAttribute("data-bug-id")));
  });

  el.bugStageCard.classList.toggle("solved", cozuldu);
  el.bugAvatar.textContent = cozuldu ? "✅" : "🐛";
  el.bugDiffChip.textContent = bug.zorluk;
  el.bugCategoryChip.textContent = bug.kategori;
  el.bugXpBadge.textContent = cozuldu ? "✓ Düzeltildi" : `+${bug.xp_odulu} XP`;
  el.bugTitle.textContent = `Bug #${bug.sira}: ${bug.baslik}`;
  el.bugStory.textContent = bug.hikaye;
  el.bugMissionTitle.textContent = bug.gorev.baslik;
  el.bugMissionDesc.textContent = bug.gorev.aciklama;

  bugIpuclariniCiz();
}

function bugIpuclariniCiz() {
  const bug = aktifBuguGetir();
  const ipuclari = bug?.gorev?.ipuclari || [];
  el.bugHintCounter.textContent = `${state.acikBugIpucuSayisi}/${ipuclari.length}`;
  el.bugHintBtn.disabled = state.acikBugIpucuSayisi >= ipuclari.length;
  el.bugHintsList.innerHTML = ipuclari
    .slice(0, state.acikBugIpucuSayisi)
    .map(
      (ipucu, idx) =>
        `<div class="hint-item"><strong>İpucu ${idx + 1}:</strong> ${escapeHtml(ipucu)}</div>`
    )
    .join("");
}

function sonrakiBuguBul() {
  const idx = state.buglar.findIndex((b) => b.id === state.aktifBugId);
  if (idx >= 0 && idx + 1 < state.buglar.length) return state.buglar[idx + 1];
  return null;
}

/* ===== Hizli Basvuru (Kopya Kagidi) Modali ===== */
function hizliBasvuruyuAc() {
  el.cheatSearchInput.value = "";
  state.aktifRehberKategori = "Tümü";
  hizliBasvuruyuCiz();
  el.cheatModal.classList.remove("hidden");
  el.cheatSearchInput.focus();
}

function hizliBasvuruyuCiz() {
  const kartlar = state.hizliBasvuru || [];
  const kategoriler = ["Tümü", ...new Set(kartlar.map((k) => k.kategori))];

  el.cheatCats.innerHTML = kategoriler
    .map(
      (kat) => `
      <button class="btn btn-xs ${state.aktifRehberKategori === kat ? "btn-secondary" : "btn-ghost"}" data-kat="${escapeHtml(kat)}" type="button">
        ${escapeHtml(kat)}
      </button>
    `
    )
    .join("");

  el.cheatCats.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.aktifRehberKategori = btn.getAttribute("data-kat") || "Tümü";
      hizliBasvuruyuCiz();
    });
  });

  const arama = (el.cheatSearchInput.value || "").trim().toLowerCase();
  const filtreli = kartlar.filter((k) => {
    const katOk = state.aktifRehberKategori === "Tümü" || k.kategori === state.aktifRehberKategori;
    const aramaOk =
      !arama ||
      k.baslik.toLowerCase().includes(arama) ||
      k.ozet.toLowerCase().includes(arama) ||
      k.kod.toLowerCase().includes(arama);
    return katOk && aramaOk;
  });

  if (filtreli.length === 0) {
    el.cheatGrid.innerHTML = `<div class="console-empty">Aramana uygun özet kart bulunamadı.</div>`;
    return;
  }

  el.cheatGrid.innerHTML = filtreli
    .map(
      (k) => `
      <article class="cheat-card">
        <div class="cheat-card-head">
          <h3>${escapeHtml(k.baslik)}</h3>
          <button class="btn btn-xs btn-ghost copy-cheat-btn" data-id="${escapeHtml(k.id)}" type="button">📋 Kopyala</button>
        </div>
        <p>${escapeHtml(k.ozet)}</p>
        <pre class="cheat-code"><code>${koduRenklendirHtml(k.kod)}</code></pre>
      </article>
    `
    )
    .join("");

  el.cheatGrid.querySelectorAll(".copy-cheat-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const kart = kartlar.find((k) => k.id === btn.getAttribute("data-id"));
      if (!kart) return;
      try {
        await navigator.clipboard.writeText(kart.kod);
        bildirimGoster(`📋 '${kart.baslik}' kodu kopyalandı!`);
      } catch {
        bildirimGoster("Kopyalama için kodu seçip Ctrl+C kullanabilirsin.");
      }
    });
  });
}

/* ===== Hiz Yarisi (4 Sikli Sureli + Hasar Sistemi) ===== */
function hizZamanlayicilariniTemizle() {
  if (state.hiz.zamanlayici) {
    clearInterval(state.hiz.zamanlayici);
    state.hiz.zamanlayici = null;
  }
  if (state.hiz.gecisZamanlayici) {
    clearTimeout(state.hiz.gecisZamanlayici);
    state.hiz.gecisZamanlayici = null;
  }
}

function hizYarisiniAc() {
  mevcutKoduSakla();
  hizZamanlayicilariniTemizle();
  state.hiz.aktif = false;
  state.mod = "speed";
  gorunumuGuncelle();
  yanMenuyuCiz();

  el.speedLobby.classList.remove("hidden");
  el.speedPlaying.classList.add("hidden");
  el.speedSummary.classList.add("hidden");

  const il = state.ilerleme || {};
  el.speedBestScore.textContent = il.hiz_rekor_skor || 0;
  el.speedBestStreak.textContent = `x${il.hiz_en_iyi_seri || 0}`;
  el.speedPlayCount.textContent = il.hiz_oyun_sayisi || 0;
}

async function hizYarisiniBaslat() {
  hizZamanlayicilariniTemizle();
  const ayar = HIZ_ZORLUKLARI[state.hiz.zorluk] || HIZ_ZORLUKLARI.classic;

  try {
    const veri = await apiIstegi("/api/speed-questions");
    state.hiz.oturumId = veri.oturum_id || null;
    state.hiz.sorular = veri.sorular || [];
  } catch (err) {
    bildirimGoster(`Sorular yüklenemedi: ${err.message}`);
    return;
  }

  if (state.hiz.sorular.length === 0) {
    bildirimGoster("Yarış için soru bulunamadı.");
    return;
  }

  Object.assign(state.hiz, {
    aktif: true,
    kilitli: false,
    indeks: 0,
    hp: 100,
    maxHp: 100,
    sure: ayar.sure,
    maxSure: ayar.sure,
    hasar: ayar.hasar,
    bonusSn: ayar.bonusSn,
    skor: 0,
    dogru: 0,
    yanlis: 0,
    seri: 0,
    enIyiSeri: 0,
  });

  el.speedLobby.classList.add("hidden");
  el.speedSummary.classList.add("hidden");
  el.speedPlaying.classList.remove("hidden");

  hizHudGuncelle();
  hizSorusunuCiz();

  state.hiz.zamanlayici = setInterval(() => {
    if (!state.hiz.aktif) return;
    state.hiz.sure = Math.max(0, +(state.hiz.sure - 0.2).toFixed(1));
    hizHudGuncelle();
    if (state.hiz.sure <= 0) {
      hizYarisiniBitir("sure");
    }
  }, 200);
}

function hizHudGuncelle() {
  const h = state.hiz;
  el.playerHpText.textContent = `${h.hp} / ${h.maxHp} HP`;
  const hpYuzde = Math.max(0, Math.round((h.hp / h.maxHp) * 100));
  el.playerHpFill.style.width = `${hpYuzde}%`;
  el.playerHpFill.classList.remove("mid", "low");
  if (hpYuzde <= 35) el.playerHpFill.classList.add("low");
  else if (hpYuzde <= 65) el.playerHpFill.classList.add("mid");

  const sn = Math.ceil(h.sure);
  el.speedTimerText.textContent = `${sn}s`;
  el.speedTimerPill.classList.toggle("danger", sn <= 10);
  el.speedTimeFill.style.width = `${Math.max(0, Math.min(100, (h.sure / h.maxSure) * 100))}%`;

  el.speedScoreText.textContent = h.skor;
  el.speedStreakText.textContent = `x${h.seri}`;
}

function hizSorusunuCiz() {
  const h = state.hiz;
  if (h.indeks >= h.sorular.length) {
    hizYarisiniBitir("tamamlandi");
    return;
  }

  const soru = h.sorular[h.indeks];
  h.kilitli = false;
  el.speedQuestionCard.classList.remove("damage-flash", "correct-flash");
  el.speedFeedback.classList.add("hidden");
  el.speedTopicChip.textContent = soru.ders_baslik;
  el.speedQCounter.textContent = `Soru ${h.indeks + 1} / ${h.sorular.length}`;
  el.speedQuestionText.textContent = soru.soru;

  const harfler = ["A", "B", "C", "D"];
  el.speedOptionsGrid.innerHTML = soru.secenekler
    .map(
      (secenek, idx) => `
      <button class="speed-opt-btn" data-opt="${idx}" type="button">
        <span class="speed-opt-key">${idx + 1}</span>
        <span><strong>${harfler[idx]}.</strong> ${escapeHtml(secenek)}</span>
      </button>
    `
    )
    .join("");

  el.speedOptionsGrid.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      hizCevapla(Number(btn.getAttribute("data-opt")));
    });
  });
}

async function hizCevapla(secilenIndeks) {
  const h = state.hiz;
  if (!h.aktif || h.kilitli || !h.oturumId) return;
  h.kilitli = true;

  const soru = h.sorular[h.indeks];
  const butonlar = el.speedOptionsGrid.querySelectorAll("button");
  butonlar.forEach((btn) => {
    btn.disabled = true;
  });

  let sonuc;
  try {
    sonuc = await apiIstegi("/api/speed-answer", {
      method: "POST",
      body: JSON.stringify({
        oturum_id: h.oturumId,
        soru_id: soru.id,
        secilen_indeks: secilenIndeks,
      }),
    });
  } catch (err) {
    h.kilitli = false;
    butonlar.forEach((btn) => {
      btn.disabled = false;
    });
    bildirimGoster(`Cevap kontrol edilemedi: ${err.message}`);
    return;
  }

  if (!h.aktif) return;

  const dogruMu = Boolean(sonuc.dogru_mu);
  butonlar.forEach((btn, idx) => {
    if (idx === sonuc.dogru_indeks) btn.classList.add("correct");
    else if (idx === secilenIndeks && !dogruMu) btn.classList.add("wrong");
  });

  h.dogru = sonuc.dogru;
  h.yanlis = sonuc.yanlis;
  h.seri = sonuc.seri;
  h.enIyiSeri = sonuc.en_iyi_seri;
  h.skor = sonuc.skor;

  if (dogruMu) {
    const puan = sonuc.kazanilan_puan || 100;
    h.sure = Math.min(h.maxSure, +(h.sure + h.bonusSn).toFixed(1));

    el.speedQuestionCard.classList.add("correct-flash");
    el.speedFeedback.className = "speed-feedback ok";
    el.speedFeedback.textContent = `✅ Harika! +${puan} puan ve +${h.bonusSn}s süre kazandın!`;
    oyunSesiCal("zafer");
    hizHudGuncelle();

    h.gecisZamanlayici = setTimeout(() => {
      h.indeks += 1;
      hizSorusunuCiz();
    }, 550);
  } else {
    h.hp = Math.max(0, h.hp - h.hasar);

    el.speedQuestionCard.classList.add("damage-flash");
    el.playerHpCard.classList.add("hurt");
    el.damageFloat.textContent = `-${h.hasar} HP!`;
    el.damageFloat.classList.remove("hidden");
    setTimeout(() => {
      el.playerHpCard.classList.remove("hurt");
      el.damageFloat.classList.add("hidden");
    }, 700);

    el.speedFeedback.className = "speed-feedback bad";
    el.speedFeedback.textContent = `💥 Yanlış! -${h.hasar} HP hasar yedin. ${sonuc.aciklama || ""}`;
    oyunSesiCal("hasar");
    hizHudGuncelle();

    if (h.hp <= 0) {
      h.gecisZamanlayici = setTimeout(() => hizYarisiniBitir("hp"), 900);
    } else {
      h.gecisZamanlayici = setTimeout(() => {
        h.indeks += 1;
        hizSorusunuCiz();
      }, 1200);
    }
  }
}

async function hizYarisiniBitir(sebep) {
  const h = state.hiz;
  if (!h.aktif) return;
  h.aktif = false;
  hizZamanlayicilariniTemizle();

  el.speedPlaying.classList.add("hidden");
  el.speedSummary.classList.remove("hidden");

  if (sebep === "hp") {
    el.speedSummaryIcon.textContent = "💀";
    el.speedSummaryTitle.textContent = "Canın Bitti!";
    el.speedSummarySubtitle.textContent = "Yanlış cevaplardan gelen hasar canını sıfırladı. Bir dahaki turda daha dikkatli ol!";
    oyunSesiCal("hata");
  } else if (sebep === "sure") {
    el.speedSummaryIcon.textContent = "⏱️";
    el.speedSummaryTitle.textContent = "Süre Doldu!";
    el.speedSummarySubtitle.textContent = "Harika tempo! İşte bu turdaki performansın:";
    oyunSesiCal("zafer");
  } else {
    el.speedSummaryIcon.textContent = "🏆";
    el.speedSummaryTitle.textContent = "Yarış Tamamlandı!";
    el.speedSummarySubtitle.textContent = "Soru destesini başarıyla bitirdin!";
    oyunSesiCal("boss_zafer");
    konfetiPatlat(50);
  }

  el.sumScore.textContent = h.skor;
  el.sumAccuracy.textContent = `${h.dogru} / ${h.yanlis}`;
  el.sumHp.textContent = `${h.hp} HP`;
  el.sumXp.textContent = "Kaydediliyor...";

  try {
    const sonuc = await apiIstegi("/api/speed-finish", {
      method: "POST",
      body: JSON.stringify({
        oturum_id: h.oturumId,
      }),
    });

    if (sonuc.ilerleme) {
      state.ilerleme = sonuc.ilerleme;
      ustCubuguCiz();
      yanMenuyuCiz();
    }
    el.sumXp.textContent = `+${sonuc.kazanilan_xp} XP`;
    if (sonuc.yeni_rekor) {
      konfetiPatlat(50);
      bildirimGoster(`⚡ YENİ HIZ REKORU: ${h.skor} Puan!`);
    }
    yeniRozetleriDuyur(sonuc.yeni_rozetler);
    gunlukOdulleriDuyur(sonuc.yeni_gunluk_oduller);
  } catch (err) {
    el.sumXp.textContent = "+0 XP";
    bildirimGoster(`Skor kaydedilemedi: ${err.message}`);
  }
}

function dersIceriginiCiz() {
  const ders = aktifDersiGetir();
  if (!ders) return;
  const il = state.ilerleme;

  el.lessonOrderChip.textContent = `Ders ${ders.sira}`;
  el.lessonLevelChip.textContent = ders.zorluk;
  el.lessonTimeChip.textContent = `~${ders.sure_dk} dk`;
  el.lessonTitle.textContent = ders.baslik;
  el.lessonSubtitle.textContent = ders.alt_baslik;

  const gorevBitti = il.tamamlanan_gorevler.includes(ders.id);
  const quizBitti = il.tamamlanan_quizler.includes(ders.id);
  el.taskTabStatus.textContent = gorevBitti ? "✓" : "";
  el.quizTabStatus.textContent = quizBitti ? "✓" : "";

  const ilkBolum = ders.anlatim?.[0] || {};
  const sonBolum = ders.anlatim?.[ders.anlatim.length - 1] || {};
  const kazanimlar =
    Array.isArray(ders.kazanimlar) && ders.kazanimlar.length
      ? ders.kazanimlar
      : ilkBolum._kazanimlar || [];
  const sikHatalar =
    Array.isArray(ders.sik_hatalar) && ders.sik_hatalar.length
      ? ders.sik_hatalar
      : sonBolum._sik_hatalar || [];
  const gercekHayat = ders.gercek_hayat || sonBolum._gercek_hayat || "";

  const kazanimlarHtml =
    Array.isArray(kazanimlar) && kazanimlar.length
      ? `
      <details class="concept-card goals-card" open>
        <summary class="goals-summary">
          <h3>💡 Bu Derste Neler Öğreneceksin?</h3>
          <span class="chevron" aria-hidden="true">▾</span>
        </summary>
        <ul class="goals-list">
          ${kazanimlar.map((k) => `<li>${metniBicimlendir(k)}</li>`).join("")}
        </ul>
      </details>
    `
      : "";

  const anlatimHtml = ders.anlatim
    .map((bolum, idx) => {
      const maddelerHtml =
        Array.isArray(bolum.maddeler) && bolum.maddeler.length
          ? `<ul class="concept-bullets">${bolum.maddeler
              .map((m) => `<li>${metniBicimlendir(m)}</li>`)
              .join("")}</ul>`
          : "";
      const kodHtml = bolum.kod
        ? `
        <div class="concept-code-wrap">
          <div class="concept-code-bar">
            <span>Python Örneği</span>
            <button class="btn btn-xs btn-ghost try-concept-btn" data-concept-idx="${idx}" type="button">▶ Dene</button>
          </div>
          <pre class="concept-code"><code>${koduRenklendirHtml(bolum.kod)}</code></pre>
          ${
            bolum.cikti
              ? `<div class="concept-output"><span class="concept-output-label">Çıktı</span><pre>${escapeHtml(bolum.cikti)}</pre></div>`
              : ""
          }
        </div>
      `
        : "";
      const ipucuHtml = bolum.ipucu
        ? `<div class="concept-tip"><strong>📌 Dikkat:</strong> ${metniBicimlendir(bolum.ipucu)}</div>`
        : "";
      return `
      <article class="concept-card">
        <div class="concept-head">
          <span class="concept-step">${idx + 1}</span>
          <h3>${escapeHtml(bolum.baslik)}</h3>
        </div>
        <div class="concept-prose">${paragraflariBicimlendir(bolum.metin)}</div>
        ${maddelerHtml}
        ${kodHtml}
        ${ipucuHtml}
      </article>
    `;
    })
    .join("");

  const sikHatalarHtml =
    Array.isArray(sikHatalar) && sikHatalar.length
      ? `
      <article class="concept-card pitfalls-card">
        <h3>⚠️ Sık Yapılan Hatalar ve Doğru Kullanım</h3>
        <div class="pitfalls-list">
          ${sikHatalar
            .map(
              (h) => `
            <div class="pitfall-item">
              <div class="pitfall-title">${escapeHtml(h.baslik)}</div>
              <div class="pitfall-compare">
                <div class="pitfall-box wrong">
                  <span class="pitfall-tag">❌ Yanlış</span>
                  <pre><code>${koduRenklendirHtml(h.yanlis)}</code></pre>
                </div>
                <div class="pitfall-box right">
                  <span class="pitfall-tag">✅ Doğru</span>
                  <pre><code>${koduRenklendirHtml(h.dogru)}</code></pre>
                </div>
              </div>
              <p class="pitfall-desc">${metniBicimlendir(h.aciklama)}</p>
            </div>
          `
            )
            .join("")}
        </div>
      </article>
    `
      : "";

  const gercekHayatHtml = gercekHayat
    ? `
      <article class="concept-card realworld-card">
        <h3>🌍 Gerçek Hayatta Nerede Kullanılır?</h3>
        <div class="concept-prose">${paragraflariBicimlendir(gercekHayat)}</div>
      </article>
    `
    : "";

  el.conceptsContainer.innerHTML = `${kazanimlarHtml}${anlatimHtml}${sikHatalarHtml}${gercekHayatHtml}`;

  el.conceptsContainer.querySelectorAll(".try-concept-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.getAttribute("data-concept-idx"));
      const bolum = ders.anlatim[idx];
      if (bolum?.kod) {
        ornegiEditordeDene(bolum.kod);
      }
    });
  });

  el.exampleCode.innerHTML = koduRenklendirHtml(ders.ornek_kod);
  el.missionTitle.textContent = ders.gorev.baslik;
  el.missionXpBadge.textContent = gorevBitti ? "✓ Tamamlandı" : `+${ders.gorev_xp} XP`;
  el.missionDesc.textContent = ders.gorev.aciklama;

  ipuclariniCiz();
  el.restoreTaskBtn.classList.toggle("hidden", !state.ornekDenendi);

  el.quizXpBadge.textContent = quizBitti ? "✓ Tamamlandı" : `+${ders.quiz_xp} XP`;
  const soruSayisi = (ders.quiz || []).length;
  const esik = soruSayisi <= 3 ? soruSayisi : Math.max(1, Math.ceil((soruSayisi * 5) / 7));
  if (el.quizCountLabel) el.quizCountLabel.textContent = `${soruSayisi} Soru`;
  if (el.quizIntroText) {
    el.quizIntroText.textContent = `En az ${esik}/${soruSayisi} doğru yaparak bonus XP kazan ve dersi tamamla.`;
  }
  quiziCiz();
  sekmeGuncelle();
}

function arenaIceriginiCiz(vurusAnimasyonu = false) {
  const oyun = aktifOyunuGetir();
  if (!oyun) return;

  const yenildi = (state.ilerleme.tamamlanan_oyunlar || []).includes(oyun.id);
  const kalanHp = yenildi
    ? 0
    : state.bossHpDurumu[oyun.id] !== undefined
      ? state.bossHpDurumu[oyun.id]
      : oyun.max_hp;
  const hpYuzde = Math.max(0, Math.min(100, Math.round((kalanHp / oyun.max_hp) * 100)));

  el.arenaSwitcher.innerHTML = state.oyunlar
    .map((o) => {
      const bitti = (state.ilerleme.tamamlanan_oyunlar || []).includes(o.id);
      const aktif = o.id === oyun.id;
      return `
        <button class="btn btn-xs ${aktif ? "btn-arena active-mode" : "btn-ghost"}" data-boss-id="${escapeHtml(o.id)}" type="button">
          ${bitti ? "🏆" : o.boss_ikon} Boss ${o.sira}
        </button>
      `;
    })
    .join("");

  el.arenaSwitcher.querySelectorAll("button").forEach((b) => {
    b.addEventListener("click", () => oyunSec(b.getAttribute("data-boss-id")));
  });

  el.bossStageCard.classList.toggle("defeated", yenildi);
  if (vurusAnimasyonu) {
    el.bossStageCard.classList.remove("hit-shake");
    void el.bossStageCard.offsetWidth;
    el.bossStageCard.classList.add("hit-shake");
  }

  el.bossAvatar.textContent = yenildi ? "🏆" : oyun.boss_ikon;
  el.bossDiffChip.textContent = oyun.zorluk;
  el.bossXpBadge.textContent = yenildi ? "✓ Yenildi" : `+${oyun.xp_odulu} XP`;
  el.bossName.textContent = oyun.boss_adi;
  el.bossProjectTitle.textContent = oyun.baslik;
  el.bossHpLabel.textContent = yenildi ? "🎉 Boss Yenildi!" : "❤️ Boss Canı (HP)";
  el.bossHpNumbers.textContent = `${kalanHp} / ${oyun.max_hp} HP`;
  el.bossHpFill.style.width = `${hpYuzde}%`;

  el.bossTags.innerHTML = (oyun.etiketler || [])
    .map((t) => `<span class="meta-chip">${escapeHtml(t)}</span>`)
    .join("");

  el.bossStory.textContent = oyun.hikaye;
  el.bossGoals.innerHTML = (oyun.hedefler || [])
    .map((h) => `<li>${escapeHtml(h)}</li>`)
    .join("");

  bossIpuclariniCiz();
}

function kademeliIpucuEtiketi(idx) {
  if (idx === 0) return { sinif: "tier-1", etiket: "💡 Seviye 1 · Kavramsal İpucu" };
  if (idx === 1) return { sinif: "tier-2", etiket: "🧩 Seviye 2 · Yapı / Adım İpucu" };
  return { sinif: "tier-3", etiket: "🔑 Seviye 3 · Çözüm Yolu" };
}

function ipuclariniCiz() {
  const ders = aktifDersiGetir();
  const ipuclari = ders?.gorev?.ipuclari || [];
  el.hintCounter.textContent = `${state.acikIpucuSayisi}/${ipuclari.length}`;
  el.hintBtn.disabled = state.acikIpucuSayisi >= ipuclari.length;

  el.hintsList.innerHTML = ipuclari
    .slice(0, state.acikIpucuSayisi)
    .map((ipucu, idx) => {
      const k = kademeliIpucuEtiketi(idx);
      return `<div class="hint-item ${k.sinif}"><span class="hint-tier-badge">${k.etiket}</span><p>${escapeHtml(ipucu)}</p></div>`;
    })
    .join("");
}

function bossIpuclariniCiz() {
  const oyun = aktifOyunuGetir();
  const ipuclari = oyun?.gorev?.ipuclari || [];
  el.bossHintCounter.textContent = `${state.acikBossIpucuSayisi}/${ipuclari.length}`;
  el.bossHintBtn.disabled = state.acikBossIpucuSayisi >= ipuclari.length;

  el.bossHintsList.innerHTML = ipuclari
    .slice(0, state.acikBossIpucuSayisi)
    .map(
      (ipucu, idx) =>
        `<div class="hint-item"><strong>Savaş İpucu ${idx + 1}:</strong> ${escapeHtml(ipucu)}</div>`
    )
    .join("");
}

function sekmeGuncelle() {
  const ogren = state.aktifSekme === "learn";
  el.tabLearn.classList.toggle("active", ogren);
  el.tabLearn.setAttribute("aria-selected", String(ogren));
  el.tabQuiz.classList.toggle("active", !ogren);
  el.tabQuiz.setAttribute("aria-selected", String(!ogren));
  el.learnPanel.classList.toggle("hidden", !ogren);
  el.quizPanel.classList.toggle("hidden", ogren);
}

function quiziCiz() {
  const ders = aktifDersiGetir();
  if (!ders) return;

  const sonucHaritasi = {};
  if (state.quizSonucu?.sonuclar) {
    state.quizSonucu.sonuclar.forEach((s) => {
      sonucHaritasi[s.id] = s;
    });
  }

  el.quizContainer.innerHTML = ders.quiz
    .map((soru, sIdx) => {
      const sonuc = sonucHaritasi[soru.id];
      const secilen = state.quizSecimleri[soru.id];

      const seceneklerHtml = soru.secenekler
        .map((metin, oIdx) => {
          let ekSinif = "";
          if (secilen === oIdx) ekSinif += " selected";
          if (sonuc) {
            if (oIdx === sonuc.dogru_indeks) ekSinif += " correct";
            else if (secilen === oIdx && !sonuc.dogru_mu) ekSinif += " wrong";
          }

          return `
            <label class="quiz-option${ekSinif}">
              <input
                type="radio"
                name="${escapeHtml(soru.id)}"
                value="${oIdx}"
                ${secilen === oIdx ? "checked" : ""}
              />
              <span>${escapeHtml(metin)}</span>
            </label>
          `;
        })
        .join("");

      const aciklamaHtml = sonuc
        ? `<div class="quiz-explanation">${sonuc.dogru_mu ? "✅" : "💡"} ${escapeHtml(sonuc.aciklama)}</div>`
        : "";

      return `
        <div class="quiz-card">
          <p class="quiz-question-title">${sIdx + 1}. ${escapeHtml(soru.soru)}</p>
          <div class="quiz-options">${seceneklerHtml}</div>
          ${aciklamaHtml}
        </div>
      `;
    })
    .join("");

  el.quizContainer.querySelectorAll('input[type="radio"]').forEach((radio) => {
    radio.addEventListener("change", (ev) => {
      state.quizSecimleri[ev.target.name] = Number(ev.target.value);
      state.quizSonucu = null;
      el.quizResultBox.classList.add("hidden");
      quiziCiz();
    });
  });

  if (state.quizSonucu) {
    el.quizResultBox.classList.remove("hidden", "pass", "fail");
    el.quizResultBox.classList.add(state.quizSonucu.gecti ? "pass" : "fail");
    const xpMetni = state.quizSonucu.kazanilan_xp
      ? ` (+${state.quizSonucu.kazanilan_xp} XP kazandın!)`
      : "";
    el.quizResultBox.textContent = `${state.quizSonucu.mesaj}${xpMetni}`;
  } else {
    el.quizResultBox.classList.add("hidden");
  }
}

function sonrakiDersiBul() {
  const idx = state.dersler.findIndex((d) => d.id === state.aktifDersId);
  if (idx >= 0 && idx + 1 < state.dersler.length) return state.dersler[idx + 1];
  return null;
}

function sonrakiOyunuBul() {
  const idx = state.oyunlar.findIndex((o) => o.id === state.aktifOyunId);
  if (idx >= 0 && idx + 1 < state.oyunlar.length) return state.oyunlar[idx + 1];
  return null;
}

function konsolSonucuCiz(sonuc, kontrolModu, ozelMod = "") {
  el.execTime.textContent = sonuc.sure_ms !== undefined ? `${sonuc.sure_ms} ms` : "";
  const parcalar = [];
  const bossModu = ozelMod === "boss" || ozelMod === true;
  const bugModu = ozelMod === "bug";

  if (kontrolModu) {
    const basarili = Boolean(sonuc.gecti);
    const komboYazi = sonuc.kombo_bonusu ? ` (🔥 +${sonuc.kombo_bonusu} Kombo!)` : "";
    const xpBilgi = sonuc.kazanilan_xp ? ` <strong>+${sonuc.kazanilan_xp} XP</strong>${komboYazi}` : "";

    let butonlarHtml = "";
    if (basarili && bossModu) {
      const sonrakiBoss = sonrakiOyunuBul();
      if (sonrakiBoss) {
        butonlarHtml += `<button class="btn btn-sm btn-arena" id="goNextBossBtn" type="button">⚔️ Sonraki Boss: ${escapeHtml(sonrakiBoss.boss_adi)} →</button>`;
      }
      butonlarHtml += `<button class="btn btn-sm btn-ghost" id="goBackLessonsBtn" type="button">📚 Derslere Dön</button>`;
    } else if (basarili && bugModu) {
      const sonrakiBug = sonrakiBuguBul();
      if (sonrakiBug) {
        butonlarHtml += `<button class="btn btn-sm btn-bug" id="goNextBugBtn" type="button">🐛 Sonraki Bug: #${sonrakiBug.sira} →</button>`;
      }
      butonlarHtml += `<button class="btn btn-sm btn-ghost" id="goBackLessonsBtn" type="button">📚 Derslere Dön</button>`;
    } else if (basarili) {
      const quizBitti = state.ilerleme.tamamlanan_quizler.includes(state.aktifDersId);
      const sonrakiDers = sonrakiDersiBul();
      if (!quizBitti) {
        butonlarHtml += `<button class="btn btn-sm btn-primary" id="goQuizBtn" type="button">📝 Mini Quiz'e Geç →</button>`;
      }
      if (sonrakiDers) {
        butonlarHtml += `<button class="btn btn-sm btn-secondary" id="goNextLessonBtn" type="button">Sonraki Ders: ${escapeHtml(sonrakiDers.baslik)} →</button>`;
      }
    }

    parcalar.push(`
      <div class="status-banner ${basarili ? "success" : "warn"}">
        <div>${basarili ? (bossModu ? "🏆" : bugModu ? "🛠️" : "🎉") : bossModu ? "⚔️" : "🔎"} ${escapeHtml(sonuc.mesaj)}${xpBilgi}</div>
        ${butonlarHtml ? `<div class="status-actions">${butonlarHtml}</div>` : ""}
      </div>
    `);
  }

  if (sonuc.cikti) {
    parcalar.push(`<pre class="output-block">${escapeHtml(sonuc.cikti)}</pre>`);
  } else if (sonuc.basarili && !sonuc.hata_rehberi) {
    parcalar.push(`<pre class="output-block">(Program hatasız çalıştı, ekrana çıktı yazılmadı.)</pre>`);
  }

  if (sonuc.detaylar && sonuc.detaylar.length > 0) {
    const satirlar = sonuc.detaylar
      .map(
        (d) => `
        <div class="check-row ${d.gecti ? "pass" : "fail"}">
          <span>${d.gecti ? "✅" : "❌"}</span>
          <div>
            <strong>${escapeHtml(d.kural)}</strong><br />
            <span>${escapeHtml(d.aciklama)}</span>
          </div>
        </div>
      `
      )
      .join("");
    parcalar.push(`<div class="checks-list">${satirlar}</div>`);
  }

  if (sonuc.hata_rehberi) {
    const hr = sonuc.hata_rehberi;
    const satirEtiketi = hr.satir ? `<span class="error-line-pill">Satır ${hr.satir}</span>` : "";
    const teknikDetay = hr.orijinal
      ? `
        <details class="error-raw">
          <summary>Teknik Python hata mesajını göster</summary>
          <pre>${escapeHtml(hr.orijinal)}</pre>
        </details>
      `
      : "";

    parcalar.push(`
      <div class="error-guide">
        <div class="error-guide-head">
          <span>🛟 Türkçe Hata Rehberi: ${escapeHtml(hr.baslik)}</span>
          ${satirEtiketi}
        </div>
        <p>${escapeHtml(hr.aciklama)}</p>
        <div class="error-tip"><strong>Nasıl Düzeltirsin?</strong> ${escapeHtml(hr.ipucu)}</div>
        ${teknikDetay}
      </div>
    `);
  }

  el.consoleBody.innerHTML = parcalar.join("");

  const goQuizBtn = document.getElementById("goQuizBtn");
  if (goQuizBtn) {
    goQuizBtn.addEventListener("click", () => {
      state.aktifSekme = "quiz";
      sekmeGuncelle();
    });
  }

  const goNextBtn = document.getElementById("goNextLessonBtn");
  if (goNextBtn) {
    goNextBtn.addEventListener("click", () => {
      const sonraki = sonrakiDersiBul();
      if (sonraki) dersSec(sonraki.id);
    });
  }

  const goNextBossBtn = document.getElementById("goNextBossBtn");
  if (goNextBossBtn) {
    goNextBossBtn.addEventListener("click", () => {
      const sonraki = sonrakiOyunuBul();
      if (sonraki) oyunSec(sonraki.id);
    });
  }

  const goNextBugBtn = document.getElementById("goNextBugBtn");
  if (goNextBugBtn) {
    goNextBugBtn.addEventListener("click", () => {
      const sonraki = sonrakiBuguBul();
      if (sonraki) bugSec(sonraki.id);
    });
  }

  const goBackLessonsBtn = document.getElementById("goBackLessonsBtn");
  if (goBackLessonsBtn) {
    goBackLessonsBtn.addEventListener("click", () => {
      dersSec(state.aktifDersId || state.dersler[0]?.id);
    });
  }
}

function yeniRozetleriDuyur(yeniRozetler) {
  (yeniRozetler || []).forEach((rozet) => {
    bildirimGoster(`${rozet.ikon} Yeni Rozet Kazandın: ${rozet.ad}!`);
  });
}

function gunlukOdulleriDuyur(yeniGunlukOduller) {
  (yeniGunlukOduller || []).forEach((g) => {
    bildirimGoster(`🔥 Günlük Görev Tamamlandı: ${g.baslik} (+${g.xp} XP)!`);
  });
}

function inputGirdileriniHazirla(kod) {
  let girdiler = el.stdinInput ? el.stdinInput.value : "";
  const inputCagrilari = [...kod.matchAll(/\binput\s*\(([^)]*)\)/g)];
  if (inputCagrilari.length > 0 && !girdiler.trim()) {
    const satirlar = [];
    for (let i = 0; i < inputCagrilari.length; i += 1) {
      const hamPrompt = (inputCagrilari[i][1] || "").trim().replace(/^["']|["']$/g, "");
      const etiket = hamPrompt || `input() #${i + 1} için değer gir:`;
      const cevap = window.prompt(etiket, "");
      if (cevap === null) break;
      satirlar.push(cevap);
    }
    girdiler = satirlar.join("\n");
  }
  return girdiler;
}

async function koduCalistirIslemi() {
  if (state.calisiyor) return;
  state.calisiyor = true;
  el.runCodeBtn.disabled = true;
  el.checkTaskBtn.disabled = true;

  try {
    const kod = el.codeEditor.value;
    const girdiler = inputGirdileriniHazirla(kod);
    mevcutKoduSakla();
    const govde = { kod, girdiler };
    if (state.mod === "lesson" && !state.ornekDenendi) govde.ders_id = state.aktifDersId;
    if (state.mod === "arena") govde.oyun_id = state.aktifOyunId;
    if (state.mod === "bug") govde.bug_id = state.aktifBugId;

    const sonuc = await apiIstegi("/api/run", {
      method: "POST",
      body: JSON.stringify(govde),
    });
    if (!sonuc.basarili) oyunSesiCal("hata");
    konsolSonucuCiz(sonuc, false, state.mod === "arena" ? "boss" : state.mod === "bug" ? "bug" : "");
  } catch (err) {
    bildirimGoster(`Hata: ${err.message}`);
  } finally {
    state.calisiyor = false;
    el.runCodeBtn.disabled = false;
    el.checkTaskBtn.disabled = false;
  }
}

async function kontrolEtIslemi() {
  if (state.calisiyor || state.mod === "playground") return;
  if (state.mod === "arena") {
    await bossSaldirIslemi();
    return;
  }
  if (state.mod === "bug") {
    await bugKontrolEtIslemi();
    return;
  }

  state.calisiyor = true;
  el.runCodeBtn.disabled = true;
  el.checkTaskBtn.disabled = true;

  try {
    const kod = el.codeEditor.value;
    const sonuc = await apiIstegi("/api/check", {
      method: "POST",
      body: JSON.stringify({ ders_id: state.aktifDersId, kod }),
    });

    if (sonuc.ilerleme) {
      state.ilerleme = sonuc.ilerleme;
      ustCubuguCiz();
      yanMenuyuCiz();
      dersIceriginiCiz();
    }
    if (sonuc.gecti) {
      oyunSesiCal("zafer");
      konfetiPatlat(32);
    } else {
      oyunSesiCal("hata");
    }
    if (sonuc.kazanilan_xp > 0) {
      bildirimGoster(`✨ +${sonuc.kazanilan_xp} XP kazandın!`);
    }
    yeniRozetleriDuyur(sonuc.yeni_rozetler);
    gunlukOdulleriDuyur(sonuc.yeni_gunluk_oduller);
    konsolSonucuCiz(sonuc, true, "");
  } catch (err) {
    bildirimGoster(`Hata: ${err.message}`);
  } finally {
    state.calisiyor = false;
    el.runCodeBtn.disabled = false;
    el.checkTaskBtn.disabled = false;
  }
}

async function bugKontrolEtIslemi() {
  state.calisiyor = true;
  el.runCodeBtn.disabled = true;
  el.checkTaskBtn.disabled = true;

  try {
    const kod = el.codeEditor.value;
    const sonuc = await apiIstegi("/api/bug-check", {
      method: "POST",
      body: JSON.stringify({ bug_id: state.aktifBugId, kod }),
    });

    if (sonuc.ilerleme) {
      state.ilerleme = sonuc.ilerleme;
      ustCubuguCiz();
      yanMenuyuCiz();
      bugIceriginiCiz();
    }
    if (sonuc.gecti) {
      oyunSesiCal("zafer");
      konfetiPatlat(36);
      if (sonuc.kazanilan_xp > 0) {
        bildirimGoster(`🐛 Bug temizlendi! +${sonuc.kazanilan_xp} XP`);
      }
    } else {
      oyunSesiCal("hata");
    }
    yeniRozetleriDuyur(sonuc.yeni_rozetler);
    gunlukOdulleriDuyur(sonuc.yeni_gunluk_oduller);
    konsolSonucuCiz(sonuc, true, "bug");
  } catch (err) {
    bildirimGoster(`Hata: ${err.message}`);
  } finally {
    state.calisiyor = false;
    el.runCodeBtn.disabled = false;
    el.checkTaskBtn.disabled = false;
  }
}

async function bossSaldirIslemi() {
  state.calisiyor = true;
  el.runCodeBtn.disabled = true;
  el.checkTaskBtn.disabled = true;

  try {
    const kod = el.codeEditor.value;
    const sonuc = await apiIstegi("/api/boss-check", {
      method: "POST",
      body: JSON.stringify({ oyun_id: state.aktifOyunId, kod }),
    });

    if (sonuc.kalan_hp !== undefined) {
      state.bossHpDurumu[state.aktifOyunId] = sonuc.kalan_hp;
    }

    if (sonuc.ilerleme) {
      state.ilerleme = sonuc.ilerleme;
      ustCubuguCiz();
      yanMenuyuCiz();
    }

    const vurusOldu = (sonuc.verilen_hasar || 0) > 0;
    arenaIceriginiCiz(vurusOldu);

    if (sonuc.gecti) {
      oyunSesiCal("boss_zafer");
      konfetiPatlat(55);
      if (sonuc.kazanilan_xp > 0) {
        bildirimGoster(`🏆 Boss Yenildi! +${sonuc.kazanilan_xp} XP`);
      }
    } else if (vurusOldu) {
      oyunSesiCal("hasar");
      bildirimGoster(`⚔️ -${sonuc.verilen_hasar} HP hasar verdin!`);
    } else {
      oyunSesiCal("hata");
    }

    yeniRozetleriDuyur(sonuc.yeni_rozetler);
    gunlukOdulleriDuyur(sonuc.yeni_gunluk_oduller);
    konsolSonucuCiz(sonuc, true, "boss");
  } catch (err) {
    bildirimGoster(`Hata: ${err.message}`);
  } finally {
    state.calisiyor = false;
    el.runCodeBtn.disabled = false;
    el.checkTaskBtn.disabled = false;
  }
}

async function quiziGonderIslemi() {
  const ders = aktifDersiGetir();
  if (!ders) return;

  const eksikVar = ders.quiz.some((s) => state.quizSecimleri[s.id] === undefined);
  if (eksikVar) {
    bildirimGoster("Lütfen 7 sorunun tamamını işaretle.");
    return;
  }

  try {
    const sonuc = await apiIstegi("/api/quiz", {
      method: "POST",
      body: JSON.stringify({
        ders_id: ders.id,
        cevaplar: state.quizSecimleri,
      }),
    });
    state.quizSonucu = sonuc;
    if (sonuc.ilerleme) {
      state.ilerleme = sonuc.ilerleme;
      ustCubuguCiz();
      yanMenuyuCiz();
      dersIceriginiCiz();
    } else {
      quiziCiz();
    }
    if (sonuc.gecti) {
      oyunSesiCal("zafer");
      konfetiPatlat(34);
    } else {
      oyunSesiCal("hata");
    }
    if (sonuc.kazanilan_xp > 0) {
      bildirimGoster(`🧠 Quiz geçildi! +${sonuc.kazanilan_xp} XP`);
    }
    yeniRozetleriDuyur(sonuc.yeni_rozetler);
    gunlukOdulleriDuyur(sonuc.yeni_gunluk_oduller);
  } catch (err) {
    bildirimGoster(`Hata: ${err.message}`);
  }
}

function rozetModaliniAc() {
  const il = state.ilerleme;
  if (!il) return;
  const kazanilanlar = new Set(il.rozetler);

  el.badgesGrid.innerHTML = (il.rozet_katalogu || [])
    .map((rozet) => {
      const acik = kazanilanlar.has(rozet.id);
      return `
        <div class="badge-card ${acik ? "unlocked" : ""}">
          <div class="badge-icon">${rozet.ikon}</div>
          <div>
            <div class="badge-name">${escapeHtml(rozet.ad)} ${acik ? "✓" : "🔒"}</div>
            <div class="badge-desc">${escapeHtml(rozet.aciklama)}</div>
          </div>
        </div>
      `;
    })
    .join("");

  el.badgesModal.classList.remove("hidden");
}

function editorKlavyeYonetimi(ev) {
  if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") {
    ev.preventDefault();
    koduCalistirIslemi();
    return;
  }

  if (ev.key === "Tab") {
    ev.preventDefault();
    const bas = el.codeEditor.selectionStart;
    const son = el.codeEditor.selectionEnd;
    const deger = el.codeEditor.value;
    el.codeEditor.value = `${deger.slice(0, bas)}    ${deger.slice(son)}`;
    el.codeEditor.selectionStart = el.codeEditor.selectionEnd = bas + 4;
    satirNumaralariniGuncelle();
    return;
  }

  if (ev.key === "Enter") {
    const bas = el.codeEditor.selectionStart;
    const deger = el.codeEditor.value;
    const satirBasi = deger.lastIndexOf("\n", bas - 1) + 1;
    const mevcutSatir = deger.slice(satirBasi, bas);
    const boslukEslesme = mevcutSatir.match(/^\s*/);
    let girinti = boslukEslesme ? boslukEslesme[0] : "";
    if (mevcutSatir.trimEnd().endsWith(":")) girinti += "    ";
    if (girinti) {
      ev.preventDefault();
      const son = el.codeEditor.selectionEnd;
      el.codeEditor.value = `${deger.slice(0, bas)}\n${girinti}${deger.slice(son)}`;
      const yeniKonum = bas + 1 + girinti.length;
      el.codeEditor.selectionStart = el.codeEditor.selectionEnd = yeniKonum;
      satirNumaralariniGuncelle();
    }
  }
}

function guncellemeBildiriminiGoster(sonuc, sessizMi = false) {
  state.bekleyenGuncelleme = sonuc;
  el.menuUpdateDot?.classList.remove("hidden");
  if (el.checkUpdateBtn) {
    el.checkUpdateBtn.classList.add("has-update");
    el.checkUpdateBtn.textContent = `🔔 v${sonuc.yeni_surum}`;
  }

  const kapatilan = sessionStorage.getItem("pyss-update-dismissed");
  if (sessizMi && kapatilan === sonuc.yeni_surum) {
    return;
  }

  if (el.updateBannerTitle) {
    el.updateBannerTitle.textContent = `Pyss v${sonuc.yeni_surum} hazır! (Mevcut: v${sonuc.mevcut_surum})`;
  }
  if (el.updateBannerNotes) {
    el.updateBannerNotes.textContent = sonuc.notlar || `${sonuc.dosya_sayisi} dosya güncellenecek.`;
  }
  el.updateBanner?.classList.remove("hidden");

  if (sessizMi) {
    sesCal("success");
    bildirimGoster(`🔔 Yeni güncelleme geldi: v${sonuc.yeni_surum}!`);
  }
}

async function guncellemeyiUygula(tetikleyenButon = null) {
  const butonlar = [el.updateBannerApplyBtn, el.checkUpdateBtn].filter(Boolean);
  const eskiMetinler = butonlar.map((b) => b.textContent);
  butonlar.forEach((b) => {
    b.disabled = true;
  });
  if (tetikleyenButon) {
    tetikleyenButon.textContent = "⬇️ İndiriliyor...";
  } else if (el.updateBannerApplyBtn) {
    el.updateBannerApplyBtn.textContent = "⬇️ İndiriliyor...";
  }

  try {
    const uygulama = await apiIstegi("/api/apply-update", {
      method: "POST",
      body: "{}",
    });
    if (!uygulama.basarili) {
      bildirimGoster(`⚠️ ${uygulama.mesaj}`);
      return;
    }

    el.updateBanner?.classList.add("hidden");
    el.menuUpdateDot?.classList.add("hidden");
    sessionStorage.removeItem("pyss-update-dismissed");
    bildirimGoster(`🎉 ${uygulama.mesaj} Yenileniyor...`);
    setTimeout(() => window.location.reload(), 900);
  } catch (err) {
    bildirimGoster(`Güncelleme hatası: ${err.message}`);
  } finally {
    butonlar.forEach((b, idx) => {
      b.disabled = false;
      b.textContent = eskiMetinler[idx];
    });
  }
}

async function otomatikGuncellemeKontrolEt() {
  try {
    const sonuc = await apiIstegi("/api/check-update");
    if (sonuc.basarili && sonuc.guncelleme_var) {
      guncellemeBildiriminiGoster(sonuc, true);
    }
  } catch {
    // Cevrimdisi veya sunucu erisilemezse sessizce gec
  }
}

async function guncellemeKontrolIslemi() {
  if (!el.checkUpdateBtn) return;
  const eskiMetin = el.checkUpdateBtn.textContent;
  el.checkUpdateBtn.disabled = true;
  el.checkUpdateBtn.textContent = "⏳ Kontrol...";

  try {
    const sonuc = await apiIstegi("/api/check-update");
    if (!sonuc.basarili) {
      bildirimGoster(`⚠️ ${sonuc.mesaj}`);
      return;
    }
    if (!sonuc.guncelleme_var) {
      el.updateBanner?.classList.add("hidden");
      el.menuUpdateDot?.classList.add("hidden");
      el.checkUpdateBtn.classList.remove("has-update");
      bildirimGoster(`✅ ${sonuc.mesaj}`);
      return;
    }

    guncellemeBildiriminiGoster(sonuc, false);
    const onay = window.confirm(
      `🎉 Yeni Pyss sürümü hazır: v${sonuc.yeni_surum} (mevcut: v${sonuc.mevcut_surum})\n\n` +
        `${sonuc.notlar ? sonuc.notlar + "\n\n" : ""}` +
        `APK indirmeden ${sonuc.dosya_sayisi} dosya şimdi güncellensin mi?`
    );
    if (!onay) return;

    await guncellemeyiUygula(el.checkUpdateBtn);
  } catch (err) {
    bildirimGoster(`Güncelleme hatası: ${err.message}`);
  } finally {
    el.checkUpdateBtn.disabled = false;
    if (!el.checkUpdateBtn.classList.contains("has-update")) {
      el.checkUpdateBtn.textContent = eskiMetin;
    }
  }
}

function olaylariBagla() {
  el.mobileMenuBtn?.addEventListener("click", mobilMenuyuDegistir);
  el.closeMobileMenuBtn?.addEventListener("click", mobilMenuyuKapat);
  el.mobileBackdrop?.addEventListener("click", mobilMenuyuKapat);

  el.themeToggleBtn.addEventListener("click", temaDegistir);
  el.soundToggleBtn.addEventListener("click", sesDegistir);

  el.brandHome.addEventListener("click", () => {
    dersSec(state.aktifDersId || state.dersler[0]?.id);
  });

  el.bugBtn.addEventListener("click", () => {
    if (state.mod === "bug") {
      dersSec(state.aktifDersId || state.dersler[0]?.id);
    } else {
      bugSec(state.aktifBugId || state.buglar[0]?.id);
    }
  });
  el.sidebarBugBtn.addEventListener("click", () => bugSec(state.aktifBugId || state.buglar[0]?.id));
  el.bugBackBtn.addEventListener("click", () => dersSec(state.aktifDersId || state.dersler[0]?.id));
  el.bugHintBtn.addEventListener("click", () => {
    const bug = aktifBuguGetir();
    const toplam = bug?.gorev?.ipuclari?.length || 0;
    if (state.acikBugIpucuSayisi < toplam) {
      state.acikBugIpucuSayisi += 1;
      bugIpuclariniCiz();
    }
  });

  el.cheatBtn.addEventListener("click", hizliBasvuruyuAc);
  el.closeCheatBtn.addEventListener("click", () => el.cheatModal.classList.add("hidden"));
  el.cheatModal.addEventListener("click", (ev) => {
    if (ev.target === el.cheatModal) el.cheatModal.classList.add("hidden");
  });
  el.cheatSearchInput.addEventListener("input", hizliBasvuruyuCiz);

  el.speedBtn.addEventListener("click", () => {
    if (state.mod === "speed") {
      dersSec(state.aktifDersId || state.dersler[0]?.id);
    } else {
      hizYarisiniAc();
    }
  });

  el.sidebarSpeedBtn.addEventListener("click", hizYarisiniAc);
  el.startSpeedBtn.addEventListener("click", hizYarisiniBaslat);
  el.retrySpeedBtn.addEventListener("click", hizYarisiniBaslat);
  el.stopSpeedBtn.addEventListener("click", () => hizYarisiniBitir("manuel"));
  el.speedBackBtn.addEventListener("click", () => {
    dersSec(state.aktifDersId || state.dersler[0]?.id);
  });
  el.summaryBackBtn.addEventListener("click", () => {
    dersSec(state.aktifDersId || state.dersler[0]?.id);
  });

  document.querySelectorAll(".diff-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.hiz.zorluk = btn.getAttribute("data-diff") || "classic";
      document.querySelectorAll(".diff-card").forEach((b) => {
        b.classList.toggle("active", b === btn);
      });
    });
  });

  document.addEventListener("keydown", (ev) => {
    if (state.mod !== "speed" || !state.hiz.aktif || state.hiz.kilitli) return;
    if (["1", "2", "3", "4"].includes(ev.key)) {
      ev.preventDefault();
      hizCevapla(Number(ev.key) - 1);
    }
  });

  el.arenaBtn.addEventListener("click", () => {
    if (state.mod === "arena") {
      dersSec(state.aktifDersId || state.dersler[0]?.id);
    } else {
      oyunSec(state.aktifOyunId || state.oyunlar[0]?.id);
    }
  });

  el.arenaBackBtn.addEventListener("click", () => {
    dersSec(state.aktifDersId || state.dersler[0]?.id);
  });

  el.playgroundBtn.addEventListener("click", () => {
    if (state.mod === "playground") {
      dersSec(state.aktifDersId || state.dersler[0]?.id);
    } else {
      serbestModuAc();
    }
  });

  el.backToLessonsBtn.addEventListener("click", () => {
    dersSec(state.aktifDersId || state.dersler[0]?.id);
  });

  document.querySelectorAll(".template-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const anahtar = btn.getAttribute("data-template");
      if (SERBEST_SABLONLAR[anahtar]) {
        state.serbestKod = SERBEST_SABLONLAR[anahtar];
        el.codeEditor.value = state.serbestKod;
        satirNumaralariniGuncelle();
        koduCalistirIslemi();
      }
    });
  });

  el.tabLearn.addEventListener("click", () => {
    state.aktifSekme = "learn";
    sekmeGuncelle();
  });

  el.tabQuiz.addEventListener("click", () => {
    state.aktifSekme = "quiz";
    sekmeGuncelle();
  });

  el.tryExampleBtn.addEventListener("click", () => {
    const ders = aktifDersiGetir();
    if (!ders) return;
    ornegiEditordeDene(ders.ornek_kod);
  });

  el.restoreTaskBtn.addEventListener("click", () => {
    const ders = aktifDersiGetir();
    if (!ders) return;
    state.ornekDenendi = false;
    el.restoreTaskBtn.classList.add("hidden");
    const kayitli = state.ilerleme.kayitli_kodlar?.[ders.id];
    el.codeEditor.value = kayitli !== undefined ? kayitli : ders.gorev.baslangic_kodu;
    satirNumaralariniGuncelle();
  });

  el.hintBtn.addEventListener("click", () => {
    const ders = aktifDersiGetir();
    const toplam = ders?.gorev?.ipuclari?.length || 0;
    if (state.acikIpucuSayisi < toplam) {
      state.acikIpucuSayisi += 1;
      ipuclariniCiz();
    }
  });

  el.bossHintBtn.addEventListener("click", () => {
    const oyun = aktifOyunuGetir();
    const toplam = oyun?.gorev?.ipuclari?.length || 0;
    if (state.acikBossIpucuSayisi < toplam) {
      state.acikBossIpucuSayisi += 1;
      bossIpuclariniCiz();
    }
  });

  el.resetCodeBtn.addEventListener("click", () => {
    if (state.mod === "playground") {
      state.serbestKod = '# Pyss Serbest Kod Alanı\nprint("Merhaba Pyss!")\n';
      el.codeEditor.value = state.serbestKod;
    } else if (state.mod === "arena") {
      const oyun = aktifOyunuGetir();
      if (!oyun) return;
      el.codeEditor.value = oyun.gorev.baslangic_kodu;
    } else if (state.mod === "bug") {
      const bug = aktifBuguGetir();
      if (!bug) return;
      el.codeEditor.value = bug.gorev.baslangic_kodu;
    } else {
      const ders = aktifDersiGetir();
      if (!ders) return;
      state.ornekDenendi = false;
      el.restoreTaskBtn.classList.add("hidden");
      el.codeEditor.value = ders.gorev.baslangic_kodu;
    }
    satirNumaralariniGuncelle();
  });

function izlemeAdiminiCiz() {
  const { adimlar, indeks } = state.izleme;
  if (!adimlar || adimlar.length === 0) {
    el.consoleBody.innerHTML = `<div class="console-empty">İzlenecek çalıştırılabilir satır bulunamadı.</div>`;
    return;
  }
  const aktif = adimlar[Math.max(0, Math.min(indeks, adimlar.length - 1))];
  const degiskenSatirlari = Object.entries(aktif.degiskenler || {});
  const degiskenHtml = degiskenSatirlari.length
    ? `<table class="trace-vars"><tbody>${degiskenSatirlari
        .map(
          ([k, v]) =>
            `<tr><td class="trace-var-name">${escapeHtml(k)}</td><td class="trace-var-val">${escapeHtml(v)}</td></tr>`
        )
        .join("")}</tbody></table>`
    : `<div class="trace-empty-vars">Bu adımda tanımlı değişken yok.</div>`;

  el.consoleBody.innerHTML = `
    <div class="trace-panel">
      <div class="trace-toolbar">
        <span class="trace-counter">👣 Adım ${aktif.adim} / ${adimlar.length} · Satır ${aktif.satir}</span>
        <div class="trace-nav">
          <button class="btn btn-xs btn-ghost" id="tracePrevBtn" type="button" ${indeks <= 0 ? "disabled" : ""}>◀ Önceki</button>
          <button class="btn btn-xs btn-secondary" id="traceNextBtn" type="button" ${indeks >= adimlar.length - 1 ? "disabled" : ""}>Sonraki ▶</button>
        </div>
      </div>
      <div class="trace-line-box"><code>${koduRenklendirHtml(aktif.kod || "(satır sonu)")}</code></div>
      <div class="trace-section-title">Değişkenler</div>
      ${degiskenHtml}
      ${
        aktif.cikti
          ? `<div class="trace-section-title">O Ana Kadarki Çıktı</div><pre class="console-output">${escapeHtml(aktif.cikti)}</pre>`
          : ""
      }
    </div>
  `;

  document.getElementById("tracePrevBtn")?.addEventListener("click", () => {
    if (state.izleme.indeks > 0) {
      state.izleme.indeks -= 1;
      izlemeAdiminiCiz();
    }
  });
  document.getElementById("traceNextBtn")?.addEventListener("click", () => {
    if (state.izleme.indeks < state.izleme.adimlar.length - 1) {
      state.izleme.indeks += 1;
      izlemeAdiminiCiz();
    }
  });
}

async function koduIzleIslemi() {
  if (state.calisiyor) return;
  state.calisiyor = true;
  if (el.traceCodeBtn) el.traceCodeBtn.disabled = true;
  el.consoleBody.innerHTML = `<div class="console-empty">👣 Kod adım adım izleniyor...</div>`;
  try {
    const sonuc = await apiIstegi("/api/trace", {
      method: "POST",
      body: JSON.stringify({
        kod: el.codeEditor.value,
        girdiler: el.stdinInput ? el.stdinInput.value : "",
      }),
    });
    if (!sonuc.basarili) {
      el.consoleBody.innerHTML = `<div class="error-guide">${escapeHtml(sonuc.hata || "İzleme sırasında hata oluştu.")}</div>`;
      return;
    }
    state.izleme = { adimlar: sonuc.adimlar || [], indeks: 0 };
    izlemeAdiminiCiz();
  } catch (err) {
    el.consoleBody.innerHTML = `<div class="error-guide">İzleme hatası: ${escapeHtml(err.message)}</div>`;
  } finally {
    state.calisiyor = false;
    if (el.traceCodeBtn) el.traceCodeBtn.disabled = false;
  }
}

async function ilerlemeyiDisaAktar() {
  try {
    const veri = await apiIstegi("/api/export-progress");
    const blob = new Blob([JSON.stringify(veri, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `pyss-ilerleme-${yerelTarihAl()}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    bildirimGoster("📤 İlerleme yedeğin indirildi!");
  } catch (err) {
    bildirimGoster(`Dışa aktarma hatası: ${err.message}`);
  }
}

async function ilerlemeyiIceAktar(dosya) {
  if (!dosya) return;
  try {
    const metin = await dosya.text();
    const veri = JSON.parse(metin);
    const ilerleme = veri.ilerleme && typeof veri.ilerleme === "object" ? veri.ilerleme : veri;
    const sonuc = await apiIstegi("/api/import-progress", {
      method: "POST",
      body: JSON.stringify({ ilerleme }),
    });
    if (sonuc.ilerleme) {
      state.ilerleme = sonuc.ilerleme;
      ustCubuguCiz();
      yanMenuyuCiz();
      dersIceriginiCiz();
      bildirimGoster("📥 İlerleme yedeği başarıyla geri yüklendi!");
    }
  } catch (err) {
    bildirimGoster(`İçe aktarma hatası: ${err.message}`);
  }
}

function hizliTokenEkle(token) {
  const editor = el.codeEditor;
  if (!editor) return;
  const bas = editor.selectionStart ?? editor.value.length;
  const son = editor.selectionEnd ?? editor.value.length;
  const once = editor.value.slice(0, bas);
  const sonra = editor.value.slice(son);
  editor.value = `${once}${token}${sonra}`;
  const imlecOfset = ["print()", "()", '""'].includes(token) ? token.length - 1 : token.length;
  const yeniKonum = bas + imlecOfset;
  editor.focus();
  editor.selectionStart = editor.selectionEnd = yeniKonum;
  satirNumaralariniGuncelle();
}

function altSekmeAktifYap(sekme) {
  if (!el.mobileBottomNav) return;
  el.mobileBottomNav.querySelectorAll(".bottom-nav-btn").forEach((b) => {
    b.classList.toggle("active", b.getAttribute("data-mobile-tab") === sekme);
  });
}

  el.quickTokensBar?.querySelectorAll(".token-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      hizliTokenEkle(btn.getAttribute("data-token") || "");
    });
  });

  el.mobileBottomNav?.querySelectorAll(".bottom-nav-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sekme = btn.getAttribute("data-mobile-tab");
      mobilMenuyuKapat();
      altSekmeAktifYap(sekme);
      if (sekme === "learn") {
        if (state.mod !== "lesson") dersSec(state.aktifDersId || state.dersler[0]?.id);
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else if (sekme === "code") {
        if (state.mod === "speed") dersSec(state.aktifDersId || state.dersler[0]?.id);
        document.querySelector(".editor-pane")?.scrollIntoView({ behavior: "smooth", block: "start" });
        setTimeout(() => el.codeEditor?.focus(), 250);
      } else if (sekme === "games") {
        oyunSec(state.aktifOyunId || state.oyunlar[0]?.id);
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else if (sekme === "quests") {
        if (el.mobileDailyQuestsCard) {
          el.mobileDailyQuestsCard.open = true;
          el.mobileDailyQuestsCard.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      } else if (sekme === "profile") {
        rozetModaliniAc();
      }
    });
  });

  el.runCodeBtn.addEventListener("click", koduCalistirIslemi);
  el.traceCodeBtn?.addEventListener("click", koduIzleIslemi);
  el.checkTaskBtn.addEventListener("click", kontrolEtIslemi);
  el.exportProgressBtn?.addEventListener("click", ilerlemeyiDisaAktar);
  el.importProgressBtn?.addEventListener("click", () => el.importProgressFile?.click());
  el.importProgressFile?.addEventListener("change", (ev) => {
    const dosya = ev.target.files?.[0];
    ilerlemeyiIceAktar(dosya);
    ev.target.value = "";
  });
  el.submitQuizBtn.addEventListener("click", quiziGonderIslemi);

  el.codeEditor.addEventListener("input", satirNumaralariniGuncelle);
  el.codeEditor.addEventListener("scroll", () => {
    el.lineNumbers.scrollTop = el.codeEditor.scrollTop;
    if (el.codeHighlight) {
      el.codeHighlight.scrollTop = el.codeEditor.scrollTop;
      el.codeHighlight.scrollLeft = el.codeEditor.scrollLeft;
    }
  });
  el.codeEditor.addEventListener("keydown", editorKlavyeYonetimi);

  el.badgesBtn.addEventListener("click", rozetModaliniAc);
  el.closeBadgesBtn.addEventListener("click", () => el.badgesModal.classList.add("hidden"));
  el.badgesModal.addEventListener("click", (ev) => {
    if (ev.target === el.badgesModal) el.badgesModal.classList.add("hidden");
  });

  el.checkUpdateBtn?.addEventListener("click", guncellemeKontrolIslemi);
  el.updateBannerApplyBtn?.addEventListener("click", () => {
    guncellemeyiUygula(el.updateBannerApplyBtn);
  });
  el.updateBannerCloseBtn?.addEventListener("click", () => {
    el.updateBanner?.classList.add("hidden");
    if (state.bekleyenGuncelleme?.yeni_surum) {
      sessionStorage.setItem("pyss-update-dismissed", state.bekleyenGuncelleme.yeni_surum);
    }
  });

  el.resetProgressBtn.addEventListener("click", async () => {
    const onay = window.confirm("Tüm XP, kombo, rozet, ders ve Boss kayıtlarını sıfırlamak istiyor musun?");
    if (!onay) return;
    try {
      const sonuc = await apiIstegi("/api/reset", { method: "POST", body: "{}" });
      localStorage.removeItem("pyss-progress-backup");
      state.ilerleme = sonuc.ilerleme;
      state.bossHpDurumu = {};
      ustCubuguCiz();
      dersSec(state.dersler[0].id);
      bildirimGoster("İlerleme sıfırlandı. Yeniden başlamaya hazırsın!");
    } catch (err) {
      bildirimGoster(`Sıfırlama hatası: ${err.message}`);
    }
  });
}

async function baslat() {
  tercihleriYukle();
  olaylariBagla();

  if ("serviceWorker" in navigator) {
    const yerelMi = ["127.0.0.1", "localhost"].includes(window.location.hostname);
    if (yerelMi) {
      // Yerel sunucu ve Android gomulu WebView'de eski onbellek kalmamasi icin SW temizle
      navigator.serviceWorker.getRegistrations().then((regs) => {
        regs.forEach((r) => r.unregister());
      }).catch(() => {});
      if ("caches" in window) {
        caches.keys().then((ks) => ks.forEach((k) => caches.delete(k))).catch(() => {});
      }
    } else {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }
  }

  try {
    const veri = await apiIstegi("/api/state");
    state.dersler = veri.dersler || [];
    state.oyunlar = veri.oyunlar || [];
    state.buglar = veri.buglar || [];
    state.hizliBasvuru = veri.hizli_basvuru || [];
    state.ilerleme = veri.ilerleme;
    if (el.appVersionPill && veri.surum) {
      el.appVersionPill.textContent = `v${veri.surum}`;
    }

    // Ucretsiz bulut sunucusu uyuyup sifirlandiysa telefon yedeginden otomatik geri yukle
    try {
      const hamYedek = localStorage.getItem("pyss-progress-backup");
      if (hamYedek) {
        const yedek = JSON.parse(hamYedek);
        if ((yedek.xp || 0) > (state.ilerleme?.xp || 0)) {
          const senkron = await apiIstegi("/api/sync", {
            method: "POST",
            body: JSON.stringify({ ilerleme: yedek }),
          });
          if (senkron.ilerleme) state.ilerleme = senkron.ilerleme;
        }
      }
    } catch {
      // Yedek okunamazsa normal devam et
    }

    ustCubuguCiz();

    const siradaki =
      state.dersler.find((d) => !state.ilerleme.tamamlanan_dersler.includes(d.id)) ||
      state.dersler[0];
    if (siradaki) dersSec(siradaki.id);

    // Uygulama acildiginda internet varsa sessizce yeni surumu kontrol et
    setTimeout(otomatikGuncellemeKontrolEt, 1100);
  } catch (err) {
    el.consoleBody.innerHTML = `<div class="error-guide">Pyss sunucusuna bağlanılamadı: ${escapeHtml(err.message)}</div>`;
  }
}

baslat();
