"""Curated casual Indonesian polish overrides for UI, buttons, and the entire opening Prologue/Tutorials."""
from __future__ import annotations

import translate_pipeline as tp

POLISHED_OVERRIDES = {
    # ---- UI / LayoutMsg & Short Tokens ---------------------------------------
    "AM": "AM",
    "PM": "PM",
    "A": "A",
    "B": "B",
    "C": "C",
    "S": "S",
    "a": "a",
    "ID": "ID",
    "Normal": "Normal",
    "Retro": "Retro",
    "Cinema": "Sinema",
    "Total": "Total",
    "Today's Total": "Total Hari Ini",
    "Total Owned": "Total Punya",
    "Dream Address": "Dream Address",
    "What's the Dream Address?": "Apa Dream Address-nya?",
    "Make a new island.": "Bikin pulau baru.",
    "Please choose your style.": "Pilih gayamu yuk.",
    "You can change this later.": "Bisa kamu ubah lagi nanti kok.",
    "Make it!": "Bikin!",
    "Get Miles!": "Ambil Miles!",
    "You got Nook Miles!": "Kamu dapat Nook Miles!",
    "You have new messages.": "Ada pesan baru nih.",
    "Not Registered": "Belum Terdaftar",
    "There are no registered songs.": "Belum ada lagu yang terdaftar.",
    "Take Off": "Lepas",
    "I got a DIY recipe!": "Aku dapat DIY Recipe!",
    "Please come again!": "Mampir lagi ya!",
    "Soundscapes": "Suasana Suara",
    "Back to Floor": "Balik ke Lantai",
    "Return to Pockets": "Balik ke Kantong",
    "Cancel.": "Batal.",
    "Which island will you visit?": "Mau berkunjung ke pulau mana?",
    "Where should the copy go?": "Mau simpan salinannya di mana?",
    "Delete this island?": "Hapus pulau ini?",
    "Copy this island?": "Salin pulau ini?",
    "Please wait...": "Tunggu sebentar ya...",
    "Saving...": "Lagi nyimpan...",
    "Loading...": "Lagi memuat...",
    "Save & End": "Simpan & Keluar",
    "Save and End": "Simpan & Keluar",
    "No.": "Nggak.",
    "Nope.": "Nggak.",
    "OK.": "Oke.",
    "OK!": "Oke!",
    "I'm not sure...": "Aku kurang yakin...",
    "On it!": "Siap laksanakan!",
    "You know it!": "Pastinya dong!",
    "It's a done deal!": "Beres, udah jadi!",
    "The sweetest!": "Paling mantap!",
    "Looks good to me!": "Keren kok menurutku!",
    "Looks great!": "Keren banget!",
    "Looks nice, don't it?": "Keren juga, kan?",
    "Maybe reconsider?": "Coba pikirin lagi deh?",
    "I'll find you a spot!": "Biar aku cariin tempat!",
    "Something seems off.": "Kayaknya ada yang kurang pas.",
    "A sleeping bag.": "Sleeping bag.",
    "A lamp.": "Lampu.",
    "Some food.": "Makanan.",
    "Something to kill time.": "Barang buat ngisi waktu luang.",
    "Yes, it is!": "Iya, baru pertama!",
    "I'm moving.": "Aku lagi pindahan.",
    "Actually, never mind.": "Eh, nggak jadi deh.",
    "How do I do that?": "Gimana caranya?",
    "Yes, please!": "Iya, boleh!",
    "Can I hear it all again?": "Boleh diulang penjelasannya?",
    "No, not right now.": "Nggak dulu deh.",
    "Cancel it.": "Batalkan aja.",
    "Keep going.": "Lanjut terus.",
    "Please search again.": "Coba cari lagi ya.",
    "No, thank you.": "Nggak usah, makasih.",
    "Yes, that is correct.": "Iya, benar banget.",
    "Sounds great!": "Keren banget!",
    "It rocks!": "Mantap jiwa!",
    "Ab-solutely!": "Setuju banget!",
    "Howdy!": "Halo semuanya!",
    "A word or two!": "Satu atau dua kata!",
    "You can count on me!": "Serahin aja ke aku!",
    "Maybe I'll go do that.": "Boleh deh, aku istirahat dulu.",
    "I'm not tired yet!": "Aku belum capek kok!",
    "No problem.": "Beres, santai aja.",
    "I'd like to look around.": "Aku mau lihat-lihat dulu.",
    "Sure.": "Boleh.",
    "I need more time.": "Bentar ya, aku butuh waktu lagi.",
    "Disposal is fine.": "Buang aja, nggak apa-apa.",
    "Pick something else.": "Pilih barang lain aja.",
    "Explain that all again!": "Jelasin lagi dong!",
    "I put up the tent!": "Tendanya udah aku pasang!",
    "This looks good.": "Di sini bagus kok.",

    # ---- Prologue 1: Airport Check-in (Timmy & Tommy) ------------------------
    "⟦0⟧Good morning!⟦1⟧⟦2⟧⟦3⟧⟦4⟧ We're so excited to\nhave you here!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧...have you here!⟦9⟧⟦10⟧⟦11⟧⟦12⟧":
        "⟦0⟧Selamat pagi!⟦1⟧⟦2⟧⟦3⟧⟦4⟧ Kami senang banget\nkamu datang ke sini!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧...datang ke sini!⟦9⟧⟦10⟧⟦11⟧⟦12⟧",
    "⟦0⟧Good afternoon!⟦1⟧⟦2⟧ ⟦3⟧⟦4⟧We're so excited to\nhave you here!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧...have you here!⟦9⟧⟦10⟧⟦11⟧⟦12⟧":
        "⟦0⟧Selamat siang!⟦1⟧⟦2⟧ ⟦3⟧⟦4⟧Kami senang banget\nkamu datang ke sini!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧...datang ke sini!⟦9⟧⟦10⟧⟦11⟧⟦12⟧",
    "⟦0⟧Good evening!⟦1⟧⟦2⟧ ⟦3⟧⟦4⟧We're so excited to\nhave you here!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧...have you here!⟦9⟧⟦10⟧⟦11⟧⟦12⟧":
        "⟦0⟧Selamat malam!⟦1⟧⟦2⟧ ⟦3⟧⟦4⟧Kami senang banget\nkamu datang ke sini!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧...datang ke sini!⟦9⟧⟦10⟧⟦11⟧⟦12⟧",
    "⟦0⟧Let us be the first to congratulate\nyou ⟦1⟧⟦2⟧on your wise decision to sign\nup for this adventure.\nWelcome⟦3⟧to the check-in counter\nfor your ⟦4⟧⟦5⟧Deserted Island Getaway\nPackage!⟦6⟧⟦7⟧⟦8⟧⟦9⟧There is so much to look forward to!⟦10⟧⟦11⟧\n⟦12⟧⟦13⟧But first, let us introduce ourselves.⟦14⟧\n⟦15⟧I'm ⟦16⟧Timmy ⟦17⟧with Nook Inc.":
        "⟦0⟧Selamat ya ⟦1⟧⟦2⟧atas pilihan tepatmu buat\nikut petualangan seru ini!\nSelamat datang⟦3⟧di konter check-in untuk\n⟦4⟧⟦5⟧Deserted Island Getaway Package!⟦6⟧⟦7⟧⟦8⟧⟦9⟧Bakal banyak banget hal seru menantimu!⟦10⟧⟦11⟧\n⟦12⟧⟦13⟧Tapi kenalan dulu yuk.⟦14⟧\n⟦15⟧Aku ⟦16⟧Timmy ⟦17⟧dari Nook Inc.",
    "⟦0⟧We'll be flying to the island with\nyou to help you get settled.⟦1⟧⟦2⟧⟦3⟧Think of us as your partners.\nWe're in it for the long haul!⟦4⟧⟦5⟧⟦6⟧\nSo, let's get started, ⟦7⟧shall we?":
        "⟦0⟧Kami bakal ikut terbang ke pulau bareng\nkamu buat bantuin persiapanmu.⟦1⟧⟦2⟧⟦3⟧Anggap aja kami partner-mu.\nKami bakal nemenin terus kok!⟦4⟧⟦5⟧⟦6⟧\nYuk kita mulai sekarang, ⟦7⟧oke?",
    "⟦0⟧Now then, we'll need to look up\nyour application.⟦1⟧ ⟦2⟧⟦3⟧Can we have your\n⟦4⟧name⟦5⟧ and ⟦6⟧birthday⟦7⟧?⟦8⟧⟦9⟧⟦10⟧⟦11⟧ ...birthday?⟦12⟧⟦13⟧":
        "⟦0⟧Nah, kami cek data pendaftaranmu dulu ya.⟦1⟧\n⟦2⟧⟦3⟧Boleh tahu ⟦4⟧nama⟦5⟧ dan ⟦6⟧ulang tahunmu⟦7⟧?⟦8⟧⟦9⟧⟦10⟧⟦11⟧ ...ulang tahunmu?⟦12⟧⟦13⟧",
    "⟦0⟧Our next step will be to take a\npicture of you, ⟦1⟧.⟦2⟧⟦3⟧Oh, don't worry!⟦4⟧⟦5⟧ Take as much time\nas you need ⟦6⟧⟦7⟧to get yourself looking\njust the way you want.\n⟦8⟧⟦9⟧We'll be ready when you are!⟦10⟧⟦11⟧⟦12⟧⟦13⟧ ...you are!⟦14⟧⟦15⟧⟦16⟧":
        "⟦0⟧Langkah berikutnya, kita foto dulu ya, ⟦1⟧.⟦2⟧⟦3⟧Santai aja!⟦4⟧⟦5⟧ Atur penampilanmu sesukamu\n⟦6⟧⟦7⟧nggak perlu buru-buru.\n⟦8⟧⟦9⟧Kami siap kapan pun kamu siap!⟦10⟧⟦11⟧⟦12⟧⟦13⟧ ...kamu siap!⟦14⟧⟦15⟧⟦16⟧",
    "⟦0⟧⟦1⟧Great! You're all set.⟦2⟧⟦3⟧⟦4⟧⟦5⟧ ...all set!⟦6⟧⟦7⟧⟦8⟧⟦9⟧⟦10⟧I'll just go ahead ⟦11⟧⟦12⟧and add that\npicture to your records.":
        "⟦0⟧⟦1⟧Sip! Udah beres.⟦2⟧⟦3⟧⟦4⟧⟦5⟧ ...udah beres!⟦6⟧⟦7⟧⟦8⟧⟦9⟧⟦10⟧Biar aku ⟦11⟧⟦12⟧simpan fotonya ke data kamu ya.",
    "And now⟦0⟧⟦1⟧let's start talking about\nyour new home. ⟦2⟧⟦3⟧So exciting!⟦4⟧⟦5⟧⟦6⟧⟦7⟧ ...exciting!⟦8⟧⟦9⟧":
        "Nah sekarang⟦0⟧⟦1⟧yuk bahas rumah barumu.\n⟦2⟧⟦3⟧Seru banget nih!⟦4⟧⟦5⟧⟦6⟧⟦7⟧ ...seru banget!⟦8⟧⟦9⟧",
    "⟦0⟧Wonderful choice!⟦1⟧⟦2⟧⟦3⟧⟦4⟧ ...choice!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧I can't wait\nto⟦9⟧ show it off to you.":
        "⟦0⟧Pilihan keren banget!⟦1⟧⟦2⟧⟦3⟧⟦4⟧ ...keren banget!⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧Aku nggak sabar\n⟦9⟧nunjukin pulaunya ke kamu.",
    "⟦0⟧Ah, but before we depart, I have\njust one final question for you⟦1⟧⟦2⟧⟦3⟧⟦4⟧If you could only bring ONE thing\nwith you to a deserted island,⟦5⟧\n⟦6⟧what would it be?⟦7⟧⟦8⟧⟦9⟧⟦10⟧ ...what would it be?⟦11⟧⟦12⟧":
        "⟦0⟧Eh, sebelum berangkat, ada satu\npertanyaan terakhir nih buat kamu⟦1⟧⟦2⟧⟦3⟧⟦4⟧Kalau cuma boleh bawa SATU barang ke\npulau terpencil,⟦5⟧ ⟦6⟧kamu bakal bawa apa?⟦7⟧⟦8⟧⟦9⟧⟦10⟧ ...bawa apa?⟦11⟧⟦12⟧",
    "⟦0⟧How interesting⟦1⟧⟦2⟧⟦3⟧Oh!⟦4⟧ ⟦5⟧I'm sorry, that was just a\nhypothetical question.⟦6⟧⟦7⟧Nook Inc. will fully cover all of your\nbasic needs! ⟦8⟧⟦9⟧Yes, yes!":
        "⟦0⟧Menarik banget⟦1⟧⟦2⟧⟦3⟧Oh!⟦4⟧ ⟦5⟧Maaf ya, itu cuma\npertanyaan iseng aja kok.⟦6⟧⟦7⟧Semua kebutuhan dasarmu udah ditanggung\nNook Inc.! ⟦8⟧⟦9⟧Tenang aja!",
    "⟦0⟧⟦1⟧Ah, perfect timing! ⟦2⟧C'mon!⟦3⟧⟦4⟧⟦5⟧ Let's all\nboard the plane together! ⟦6⟧⟦7⟧⟦8⟧⟦9⟧...together!⟦10⟧⟦11⟧":
        "⟦0⟧⟦1⟧Pas banget waktunya! ⟦2⟧Yuk!⟦3⟧⟦4⟧⟦5⟧ Kita naik\npesawat bareng-bareng! ⟦6⟧⟦7⟧⟦8⟧⟦9⟧...bareng-bareng!⟦10⟧⟦11⟧",
    "⟦0⟧⟦1⟧Understood!⟦2⟧⟦3⟧⟦4⟧ ...stood!⟦5⟧⟦6⟧⟦7⟧⟦8⟧Now then, we'll need to look up\nyour application.⟦9⟧ ⟦10⟧⟦11⟧Can we have your\n⟦12⟧name⟦13⟧ and ⟦14⟧birthday⟦15⟧?⟦16⟧⟦17⟧⟦18⟧ ...birthday?⟦19⟧⟦20⟧":
        "⟦0⟧⟦1⟧Siap, dimengerti!⟦2⟧⟦3⟧⟦4⟧ ...dimengerti!⟦5⟧⟦6⟧⟦7⟧⟦8⟧Kalau gitu kami cek data pendaftaranmu dulu ya.⟦9⟧\n⟦10⟧⟦11⟧Boleh tahu ⟦12⟧nama⟦13⟧ dan ⟦14⟧ulang tahunmu⟦15⟧?⟦16⟧⟦17⟧⟦18⟧ ...ulang tahunmu?⟦19⟧⟦20⟧",
    "⟦0⟧⟦1⟧Understood!⟦2⟧⟦3⟧⟦4⟧ ...stood!⟦5⟧⟦6⟧⟦7⟧⟦8⟧You're moving off of your previous\n⟦9⟧Animal Crossing: New Horizons⟦10⟧\nisland.⟦11⟧⟦12⟧⟦13⟧ That's great!⟦14⟧ ⟦15⟧⟦16⟧ ...great!⟦17⟧⟦18⟧":
        "⟦0⟧⟦1⟧Siap, dimengerti!⟦2⟧⟦3⟧⟦4⟧ ...dimengerti!⟦5⟧⟦6⟧⟦7⟧⟦8⟧Kamu mau pindah dari pulau ⟦9⟧Animal Crossing:\nNew Horizons⟦10⟧ sebelumnya ya.⟦11⟧⟦12⟧⟦13⟧ Keren banget!⟦14⟧ ⟦15⟧⟦16⟧ ...keren!⟦17⟧⟦18⟧",
    "⟦0⟧The first step is checking your\napplication.⟦1⟧ ⟦2⟧⟦3⟧Is this your first time\napplying for one of our packages?":
        "⟦0⟧Pertama-tama, kita cek pendaftaranmu dulu ya.⟦1⟧\n⟦2⟧⟦3⟧Ini pertama kalinya kamu daftar paket kami?",
    "⟦0⟧⟦1⟧That concludes everything we need\nto do here!⟦2⟧⟦3⟧Don't worry! We'll give you an\nin-depth overview on island life⟦4⟧⟦5⟧ once\nwe're back on the ground!⟦6⟧⟦7⟧⟦8⟧ ⟦9⟧⟦10⟧...ground!⟦11⟧⟦12⟧":
        "⟦0⟧⟦1⟧Semua persiapan di sini udah beres!⟦2⟧⟦3⟧Tenang aja, kami bakal jelasin lengkap soal\nkehidupan pulau⟦4⟧⟦5⟧ begitu kita mendarat nanti!⟦6⟧⟦7⟧⟦8⟧ ⟦9⟧⟦10⟧...mendarat nanti!⟦11⟧⟦12⟧",
    "⟦0⟧⟦1⟧We've already finished everything\nthat needed to be done before we\ntake off,⟦2⟧ ⟦3⟧so please wait for boarding!⟦4⟧⟦5⟧⟦6⟧We'll give you an in-depth overview\nof island life⟦7⟧ once we're on the\nground!⟦8⟧⟦9⟧⟦10⟧⟦11⟧⟦12⟧ ...ground!⟦13⟧⟦14⟧":
        "⟦0⟧⟦1⟧Semua urusan sebelum terbang udah beres,⟦2⟧\n⟦3⟧tinggal tunggu boarding aja ya!⟦4⟧⟦5⟧⟦6⟧Kami bakal jelasin lengkap soal kehidupan\npulau⟦7⟧ begitu kita mendarat!⟦8⟧⟦9⟧⟦10⟧⟦11⟧⟦12⟧ ...mendarat!⟦13⟧⟦14⟧",
    "Welcome⟦0⟧to the check-in counter\nfor your ⟦1⟧⟦2⟧big moving-day trip\nto ⟦3⟧!⟦4⟧⟦5⟧⟦6⟧⟦7⟧There is so much to look forward to!⟦8⟧⟦9⟧\n⟦10⟧⟦11⟧But first, let us introduce ourselves.⟦12⟧\n⟦13⟧I'm ⟦14⟧Timmy ⟦15⟧with Nook Inc.":
        "Selamat datang⟦0⟧di konter check-in untuk\n⟦1⟧⟦2⟧perjalanan pindahanmu ke ⟦3⟧!⟦4⟧⟦5⟧⟦6⟧⟦7⟧Bakal banyak hal seru yang menantimu!⟦8⟧⟦9⟧\n⟦10⟧⟦11⟧Kenalan dulu yuk.⟦12⟧\n⟦13⟧Aku ⟦14⟧Timmy ⟦15⟧dari Nook Inc.",
    "⟦0⟧The two of us are already living on\n⟦1⟧. We're there to\nsupport everyone, including you!⟦2⟧⟦3⟧⟦4⟧⟦5⟧Think of us as your partners. We're in\nit for the long haul!⟦6⟧⟦7⟧⟦8⟧ So, let's get\nstarted, ⟦9⟧shall we?⟦10⟧⟦11⟧⟦12⟧ ⟦13⟧...shall we?⟦14⟧⟦15⟧":
        "⟦0⟧Kami berdua udah tinggal di ⟦1⟧.\nKami siap bantuin semua warga, termasuk kamu!⟦2⟧⟦3⟧⟦4⟧⟦5⟧Anggap aja kami partner-mu terus ke depannya!⟦6⟧⟦7⟧⟦8⟧\nYuk kita mulai, ⟦9⟧oke?⟦10⟧⟦11⟧⟦12⟧ ⟦13⟧...oke?⟦14⟧⟦15⟧",

    # ---- Prologue 1: Area & Hemisphere Select --------------------------------
    "So, tell me, ⟦0⟧⟦1⟧⟦2⟧⟦3⟧\nWhere do you live now?⟦4⟧⟦5⟧⟦6⟧⟦7⟧ ...live now?⟦8⟧⟦9⟧":
        "Jadi, kasih tahu aku dong, ⟦0⟧⟦1⟧⟦2⟧⟦3⟧\nSekarang kamu tinggal di mana?⟦4⟧⟦5⟧⟦6⟧⟦7⟧ ...di mana?⟦8⟧⟦9⟧",
    '⟦0⟧⟦1⟧Oh! ⟦2⟧Ha ha! ⟦3⟧⟦4⟧Seems like a lot of folks\nlive "elsewhere."⟦5⟧⟦6⟧⟦7⟧⟦8⟧Let\'s see if we can narrow it down.⟦9⟧':
        '⟦0⟧⟦1⟧Oh! ⟦2⟧Haha! ⟦3⟧⟦4⟧Kayaknya banyak banget yang tinggal\n"di tempat lain" ya.⟦5⟧⟦6⟧⟦7⟧⟦8⟧Yuk kita persempit lagi.⟦9⟧',
    "⟦0⟧⟦1⟧Wow! ⟦2⟧Still elsewhere, huh?⟦3⟧\n⟦4⟧Well, let's keep trying⟦5⟧⟦6⟧":
        "⟦0⟧⟦1⟧Wah! ⟦2⟧Masih di tempat lain juga?⟦3⟧\n⟦4⟧Oke deh, kita coba lagi ya⟦5⟧⟦6⟧",
    "⟦0⟧⟦1⟧Great! ⟦2⟧⟦3⟧⟦4⟧So you live in one of these\nlocations, right?":
        "⟦0⟧⟦1⟧Sip! ⟦2⟧⟦3⟧⟦4⟧Berarti kamu tinggal di salah satu\ntempat ini, kan?",
    "⟦0⟧Ah,⟦1⟧ excellent! ⟦2⟧⟦3⟧⟦4⟧That information really\nhelps us focus on just the right\nisland for you.":
        "⟦0⟧Ah,⟦1⟧ mantap! ⟦2⟧⟦3⟧⟦4⟧Info itu ngebantu banget buat nyari\npulau yang paling pas buat kamu.",
    "⟦0⟧Ah, excellent! ⟦1⟧⟦2⟧That information really\nhelps us focus on just the right\nisland for you.":
        "⟦0⟧Ah, mantap! ⟦1⟧⟦2⟧Info itu ngebantu banget buat nyari\npulau yang paling pas buat kamu.",
    "⟦0⟧So, naturally⟦1⟧we'd recommend that\nyou relocate to an island in the\n⟦2⟧northern hemisphere⟦3⟧.\n⟦4⟧There are a few more decisions to\nmake, ⟦5⟧⟦6⟧but does that sound OK\nto you so far?⟦7⟧⟦8⟧⟦9⟧ ⟦10⟧...so far?⟦11⟧⟦12⟧":
        "⟦0⟧Jadi, pastinya⟦1⟧kami saranin kamu\npindah ke pulau di ⟦2⟧belahan bumi utara⟦3⟧.\n⟦4⟧Masih ada beberapa hal lagi yang perlu\ndipilih, ⟦5⟧⟦6⟧tapi sejauh ini oke nggak buat\nkamu?⟦7⟧⟦8⟧⟦9⟧ ⟦10⟧...oke nggak?⟦11⟧⟦12⟧",
    "⟦0⟧So, naturally⟦1⟧we'd recommend that\nyou relocate to an island in the\n⟦2⟧southern hemisphere⟦3⟧.\n⟦4⟧There are a few more decisions to\nmake, ⟦5⟧⟦6⟧but does that sound OK\nto you so far?⟦7⟧⟦8⟧⟦9⟧ ⟦10⟧...so far?⟦11⟧⟦12⟧":
        "⟦0⟧Jadi, pastinya⟦1⟧kami saranin kamu\npindah ke pulau di ⟦2⟧belahan bumi selatan⟦3⟧.\n⟦4⟧Masih ada beberapa hal lagi yang perlu\ndipilih, ⟦5⟧⟦6⟧tapi sejauh ini oke nggak buat\nkamu?⟦7⟧⟦8⟧⟦9⟧ ⟦10⟧...oke nggak?⟦11⟧⟦12⟧",
    "⟦0⟧⟦1⟧Oh! ⟦2⟧You want to mix things up?⟦3⟧\n⟦4⟧Well, that can be fun!⟦5⟧⟦6⟧We'll go ahead and find the perfect\nuninhabited island⟦7⟧ in the northern\nhemisphere for you.":
        "⟦0⟧⟦1⟧Oh! ⟦2⟧Mau cari suasana musim yang beda ya?⟦3⟧\n⟦4⟧Seru juga tuh!⟦5⟧⟦6⟧Yuk kita cariin pulau terpencil\nyang pas banget⟦7⟧ di belahan bumi utara buat kamu.",
    "⟦0⟧⟦1⟧Oh! ⟦2⟧You want to mix things up?⟦3⟧\n⟦4⟧Well, that can be fun!⟦5⟧⟦6⟧We'll go ahead and find the perfect\nuninhabited island⟦7⟧ in the southern\nhemisphere for you.":
        "⟦0⟧⟦1⟧Oh! ⟦2⟧Mau cari suasana musim yang beda ya?⟦3⟧\n⟦4⟧Seru juga tuh!⟦5⟧⟦6⟧Yuk kita cariin pulau terpencil\nyang pas banget⟦7⟧ di belahan bumi selatan buat kamu.",
    "⟦0⟧In the north, you get winter in\nDecember, spring in March, summer\nin June, and fall in September⟦1⟧\n⟦2⟧Islands in the southern hemisphere\nexperience the opposite.⟦3⟧⟦4⟧So, it'll be summer in December,\nfall in March, winter in June,\nand spring in September.":
        "⟦0⟧Di utara, musim dingin di bulan\nDesember, semi di Maret, panas di Juni,\ndan gugur di September⟦1⟧\n⟦2⟧Pulau di belahan bumi selatan kebalikannya.⟦3⟧⟦4⟧Jadi musim panas di Desember, gugur di\nMaret, dingin di Juni, dan semi di\nSeptember.",
    "⟦0⟧In the south, you get summer in\nDecember, fall in March, winter in\nJune, and spring in September.\n⟦1⟧Islands in the northern hemisphere\nexperience the opposite.⟦2⟧⟦3⟧So, it'll be winter in December,\nspring in March, summer in June,\nand fall in September.":
        "⟦0⟧Di selatan, musim panas di bulan\nDesember, gugur di Maret, dingin di\nJuni, dan semi di September.\n⟦1⟧Pulau di belahan bumi utara kebalikannya.\n⟦2⟧⟦3⟧Jadi musim dingin di Desember, semi di\nMaret, panas di Juni, dan gugur di\nSeptember.",
    "⟦0⟧In other words, the weather in the\nhemispheres is exactly opposite!⟦1⟧⟦2⟧But no matter where you live, you\ncan experience all the seasons and\nthe wonders they bring.⟦3⟧":
        "⟦0⟧Intinya, cuaca di kedua belahan bumi\nitu saling berkebalikan!⟦1⟧⟦2⟧Tapi di mana pun kamu tinggal, kamu\ntetap bisa nikmatin semua musim dan\nkeseruannya kok.⟦3⟧",

    # ---- Prologue 2 & 3: Arrival, Orientation & Tent Setup -------------------
    "⟦0⟧⟦1⟧⟦2⟧We're here!⟦3⟧": "⟦0⟧⟦1⟧⟦2⟧Kita udah sampai!⟦3⟧",
    "Now, I know you must be incredibly\nexcited to explore your new island\nhome, but I have one small request⟦0⟧\n⟦1⟧Would you please join us for a\nshort orientation session in the\nnearby ⟦2⟧plaza⟦3⟧?⟦4⟧⟦5⟧Our fearless leader himself will be\ngiving a presentation, so I'd hate\nfor you to miss it.\n⟦6⟧⟦7⟧We're heading there right now if\nyou'd like to move ⟦8⟧\ue0c1⟦9⟧ ⟦10⟧to follow us!":
        "Aku tahu kamu pasti nggak sabar mau\njelajah pulau barumu, tapi ada satu\npermintaan kecil dulu nih⟦0⟧\n⟦1⟧Yuk ikut sesi orientasi singkat di\n⟦2⟧plaza⟦3⟧ sebelah sini!⟦4⟧⟦5⟧Bos besar kami sendiri yang bakal\nkasih sambutan, sayang banget kalau\nkelewatan.\n⟦6⟧⟦7⟧Kami jalan ke sana sekarang, gerakin\n⟦8⟧\ue0c1⟦9⟧ ⟦10⟧buat ikutin kami ya!",
    "⟦0⟧Would you please join us for a\nshort orientation session?⟦1⟧⟦2⟧Our fearless leader himself will be\ngiving a presentation,⟦3⟧ so I'd hate\nfor you to miss it.":
        "⟦0⟧Yuk ikut sesi orientasi singkat dulu?⟦1⟧⟦2⟧Bos besar kami sendiri yang bakal kasih\nsambutan,⟦3⟧ sayang kalau kelewatan!",
    "⟦0⟧I'll turn it over to you, ⟦1⟧Mr. Nook⟦2⟧.⟦3⟧\nOur three adventurers are ready\nto get started!":
        "⟦0⟧Silakan dilanjutkan, ⟦1⟧Mr. Nook⟦2⟧.⟦3⟧\nKetiga petualang kita udah siap mulai!",
    "⟦0⟧Yes, of course.⟦1⟧ ⟦2⟧Welcome, everyone!⟦3⟧\nWelcome to your new island.⟦4⟧⟦5⟧My name is ⟦6⟧Tom Nook⟦7⟧, and I'm the\nfounder and president of Nook Inc.⟦8⟧\nYes, yes!":
        "⟦0⟧Oke, tentu aja.⟦1⟧ ⟦2⟧Selamat datang semuanya!⟦3⟧\nSelamat datang di pulau baru kalian.⟦4⟧⟦5⟧Namaku ⟦6⟧Tom Nook⟦7⟧, pendiri sekaligus\npresiden Nook Inc.⟦8⟧ Ya, ya!",
    "But⟦0⟧⟦1⟧first things first. ⟦2⟧Yes, yes!⟦3⟧⟦4⟧I'd like each of you to choose a spot\nof your own. ⟦5⟧It's the first step to\nputting down some real roots!\n⟦6⟧I'd like you to dream big—I do have\ncertain connections in construction\nand real estate, and⟦7⟧\n⟦8⟧Ah, but I'm getting ahead of myself.⟦9⟧\nLet's just get started with a simple\n⟦10⟧⟦11⟧tent⟦12⟧, shall we?\n⟦13⟧Please collect your ⟦14⟧⟦15⟧tent ⟦16⟧from ⟦17⟧Timmy\n⟦18⟧or ⟦19⟧Tommy⟦20⟧ and then choose a spot\nto place it.":
        "Tapi⟦0⟧⟦1⟧kita mulai dari langkah pertama dulu ya. ⟦2⟧Ya, ya!⟦3⟧⟦4⟧Coba kalian masing-masing pilih lokasi\nsendiri. ⟦5⟧Ini langkah awal buat mulai hidup\nbaru di sini!\n⟦6⟧Bermimpi besar aja—aku punya banyak\nkenalan di bidang konstruksi dan\nproperti, dan⟦7⟧\n⟦8⟧Eh, aku malah kejauhan ngomongnya.⟦9⟧\nKita mulai dari ⟦10⟧⟦11⟧tenda⟦12⟧ simpel dulu ya!\n⟦13⟧Ambil ⟦14⟧⟦15⟧tendamu ⟦16⟧di ⟦17⟧Timmy ⟦18⟧atau ⟦19⟧Tommy⟦20⟧,\nlalu pilih lokasi buat masangnya.",
    "⟦0⟧⟦1⟧President Nook⟦2⟧!⟦3⟧ I've got\n⟦4⟧ here!":
        "⟦0⟧⟦1⟧Pak Nook⟦2⟧!⟦3⟧ Ini ⟦4⟧ udah datang!",
    "⟦0⟧Oh no!⟦1⟧ No Bells, ⟦2⟧?⟦3⟧⟦4⟧It's crazy, honestly. ⟦5⟧So many of my\ncustomers arrive here without two\nBells to rub together⟦6⟧":
        "⟦0⟧Waduh!⟦1⟧ Nggak bawa Bells sama sekali, ⟦2⟧?⟦3⟧⟦4⟧Gokil juga sih. ⟦5⟧Banyak banget pelangganku\ndatang ke sini kantongnya kosong melompong\ntanpa satu Bell pun⟦6⟧",
    "Once you find the perfect spot, press\n⟦0⟧\ue0a2⟦1⟧ to access your inventory. Then\nselect your ⟦2⟧⟦3⟧tent⟦4⟧ to place it.\nDon't worry—⟦5⟧you'll get a chance to\nsee what it looks like before making\nyour final decision.\nAnd you'll want a little breathing\nroom, so take your time finding a\nspace that works for you.\nOh!⟦6⟧⟦7⟧ I suppose I should probably set\nyou up with a ⟦8⟧map⟦9⟧ too⟦10⟧":
        "Kalau udah nemu tempat yang pas, tekan\n⟦0⟧\ue0a2⟦1⟧ buat buka kantongmu, lalu pilih ⟦2⟧⟦3⟧tenda⟦4⟧\nbuat masangnya.\nTenang aja—⟦5⟧kamu bisa lihat dulu tampilannya\nsebelum mutusin jadi atau nggak.\nCari area yang agak lega ya, santai aja\nnggak usah buru-buru.\nOh!⟦6⟧⟦7⟧ Sekalian aku kasih ⟦8⟧peta⟦9⟧ juga deh⟦10⟧",
    "⟦0⟧Wondering how much space your\n⟦1⟧⟦2⟧tent ⟦3⟧is going to take up?⟦4⟧⟦5⟧Try to imagine five folks standing\nside by side. ⟦6⟧That's how wide it is.⟦7⟧\n⟦8⟧Oh! ⟦9⟧And about three folks deep.":
        "⟦0⟧Penasaran ⟦1⟧⟦2⟧tendamu ⟦3⟧butuh lahan\nseluas apa?⟦4⟧⟦5⟧Bayangin aja lima orang berdiri berjejer.\n⟦6⟧Kira-kira selebar itu deh.⟦7⟧\n⟦8⟧Oh! ⟦9⟧Dan panjang ke belakangnya sekitar\ntiga orang.",
    "⟦0⟧You're the first one back, so I\nsuppose the others must still be\nsearching for just the right location.\n⟦1⟧You know⟦2⟧since you've already done\nsome scouting, the others may\nappreciate your assistance. ⟦3⟧⟦4⟧Yes, yes!":
        "⟦0⟧Kamu yang paling cepat balik, kayaknya\nyang lain masih bingung nyari lokasi nih.\n⟦1⟧Karena kamu⟦2⟧udah keliling survei lokasi,\nmereka pasti senang kalau kamu bantuin.\n⟦3⟧⟦4⟧Ya, ya!",
    "⟦0⟧Excuse me! ⟦1⟧We're setting up a\n⟦2⟧Resident Services ⟦3⟧facility in there,\nbut it's not ready for you just yet.\n⟦4⟧Please give us a little more time\nto get things ready for you.":
        "⟦0⟧Permisi! ⟦1⟧Kami lagi nyiapin fasilitas\n⟦2⟧Resident Services ⟦3⟧di dalam, tapi belum\nsiap dipakai sekarang.\n⟦4⟧Tunggu sebentar ya sampai semuanya beres.",
    "⟦0⟧Thank you! ⟦1⟧So helpful of you!": "⟦0⟧Makasih ya! ⟦1⟧Kamu ngebantu banget!",
    "⟦0⟧I promise to take great care of your\n⟦1⟧⟦2⟧": "⟦0⟧Aku janji bakal ngejaga ⟦1⟧-mu baik-baik⟦2⟧",

    # ---- Prologue 4: Campfire, Branches, Fruit, Naming Island & Cot ----------
    "⟦0⟧Welcome back, everyone!⟦1⟧ I hope\nyou all found just the right spots\nto set up your new homes.\n⟦2⟧Of course, you can sleep on it for\na while, hm?⟦3⟧ Really get a feel for\nhow it suits you.":
        "⟦0⟧Selamat datang kembali, semuanya!⟦1⟧ Semoga\nkalian semua udah nemu lokasi paling pas\nbuat rumah baru kalian.\n⟦2⟧Nanti bisa dipikirin santai sambil jalan\nkok, hm?⟦3⟧ Rasain dulu cocok atau nggaknya.",
    "⟦0⟧And with that taken care of, we can\nmove on to more serious business⟦1⟧⟦2⟧⟦3⟧Like throwing an island-warming\nparty! ⟦4⟧We'll have it right here in\nthe plaza with a roaring campfire.":
        "⟦0⟧Nah, berhubung itu udah beres, sekarang\nkita masuk ke urusan penting berikutnya⟦1⟧⟦2⟧⟦3⟧Pesta syukuran pulau baru! ⟦4⟧Kita adain\ndi plaza ini pakai api unggun yang meriah.",
    "⟦0⟧Ah, ⟦1⟧.⟦2⟧ I just wanted\nto go over what we'll need\nfor the campfire.\n⟦3⟧I think roughly ⟦4⟧10⟦5⟧ ⟦6⟧⟦7⟧tree branches⟦8⟧\nshould do the trick.⟦9⟧ You can find\nthem scattered about the island.\n⟦10⟧So, when you find one lying on\nthe ground, just press ⟦11⟧\ue0a3 ⟦12⟧to pick\nit up!\n⟦13⟧Meanwhile, I'll investigate the\n⟦14⟧-like items growing in the\ntrees. ⟦15⟧⟦16⟧I suspect they're real ⟦17⟧!":
        "⟦0⟧Ah, ⟦1⟧.⟦2⟧ Aku mau kasih tahu bahan yang\nkita butuhin buat api unggun.\n⟦3⟧Kayaknya sekitar ⟦4⟧10⟦5⟧ ⟦6⟧⟦7⟧ranting pohon⟦8⟧\nudahan cukup deh.⟦9⟧ Banyak yang berserakan\ndi sekitar pulau.\n⟦10⟧Kalau nemu di tanah, tekan aja ⟦11⟧\ue0a3 ⟦12⟧buat\nngambilnya!\n⟦13⟧Sementara itu, aku mau ngecek buah mirip\n⟦14⟧ yang tumbuh di pohon. ⟦15⟧⟦16⟧Kayaknya itu\nbeneran ⟦17⟧ asli deh!",
    "⟦0⟧Ah, welcome back.⟦1⟧ I trust you\nhad some success foraging for\n⟦2⟧⟦3⟧tree branches⟦4⟧?\n⟦5⟧Very well!⟦6⟧ Allow me to lighten\nyour load.":
        "⟦0⟧Ah, udah balik ya.⟦1⟧ Gimana, berhasil\nnyari ⟦2⟧⟦3⟧ranting pohonnya⟦4⟧?\n⟦5⟧Mantap!⟦6⟧ Sini biar aku bantu bawain.",
    "⟦0⟧Well, well!⟦1⟧ I knew you were the\nright one for the job. ⟦2⟧⟦3⟧Thank you\nonce again!\n⟦4⟧I'll go ahead and take those\n⟦5⟧⟦6⟧ ⟦7⟧off your hands and get\nstarted on the preparations!":
        "⟦0⟧Mantap!⟦1⟧ Aku tahu kamu emang paling\nbisa diandalkan. ⟦2⟧⟦3⟧Makasih banyak ya!\n⟦4⟧Biar aku bawa ⟦5⟧⟦6⟧ ⟦7⟧-nya dan langsung\nmulai persiapannya!",
    "⟦0⟧The key to getting ⟦1⟧⟦2⟧⟦3⟧ to drop⟦4⟧ is\nstanding in front of ⟦5⟧⟦6⟧⟦7⟧\n⟦8⟧tree full of fruit.\n⟦9⟧Then shake it with ⟦10⟧\ue0a0⟦11⟧!":
        "⟦0⟧Caranya biar ⟦1⟧⟦2⟧⟦3⟧ jatuh⟦4⟧, berdiri aja\ndi depan pohon ⟦5⟧⟦6⟧⟦7⟧ ⟦8⟧yang berbuah lebat.\n⟦9⟧Terus goyangin pakai ⟦10⟧\ue0a0⟦11⟧!",
    "⟦0⟧                  Ready⟦1⟧GO!": "⟦0⟧                  Siap⟦1⟧MULAI!",
    "Out of curiosity, ⟦0⟧...⟦1⟧is it ⟦2⟧⟦3⟧-shima,⟦4⟧\n⟦5⟧-jima, or⟦6⟧\n⟦7⟧-tou?":
        "Cuma penasaran nih, ⟦0⟧...⟦1⟧bacanya ⟦2⟧⟦3⟧-shima,⟦4⟧\n⟦5⟧-jima, atau⟦6⟧\n⟦7⟧-tou?",
    "⟦0⟧-tou.": "⟦0⟧-tou.",
    "Out of curiosity, ⟦0⟧,⟦1⟧\nis it ⟦2⟧⟦3⟧⟦4⟧-seom⟦5⟧ or\n⟦6⟧-do?":
        "Cuma penasaran nih, ⟦0⟧,⟦1⟧\nbacanya ⟦2⟧⟦3⟧⟦4⟧-seom⟦5⟧ atau\n⟦6⟧-do?",
    "⟦0⟧⟦1⟧                    ⟦2⟧⟦3⟧Cheers!⟦4⟧⟦5⟧": "⟦0⟧⟦1⟧                    ⟦2⟧⟦3⟧Bersulang!⟦4⟧⟦5⟧",
    "⟦0⟧Hm, so⟦1⟧⟦2⟧⟦3⟧ We've settled on a name for\nour island, and we've selected our\nResident Representative.\n⟦4⟧It's been a big day, but it's gotten\nrather late,⟦5⟧ so let's have a toast!":
        "⟦0⟧Hm, jadi⟦1⟧⟦2⟧⟦3⟧ nama pulau kita udah resmi,\ndan kita udah milih Resident Representative!\n⟦4⟧Hari ini bener-bener seru, tapi udah agak\nmalam,⟦5⟧ yuk kita bersulang!",
    "⟦0⟧Ah, ⟦1⟧. ⟦2⟧Having a\ngood time, yes?⟦3⟧⟦4⟧I know this is all a bit much, so if\nyou feel like turning in, by all\nmeans, go ahead.\n⟦5⟧We'll keep the fire burning.":
        "⟦0⟧Ah, ⟦1⟧. ⟦2⟧Seru kan acaranya?⟦3⟧⟦4⟧Aku tahu hari ini cukup melelahkan, jadi\nkalau mau tidur duluan, silakan aja ya.\n⟦5⟧Kami bakal jaga api unggunnya tetap nyala.",
    "⟦0⟧Just stop by and see me for a quick\nchat before you turn in.⟦1⟧ I have\nsomething to give you!":
        "⟦0⟧Mampir bentar ke tempatku sebelum tidur\nya.⟦1⟧ Ada sesuatu yang mau aku kasih ke kamu!",
    "⟦0⟧When everything is set up and\nyou're ready to doze off, move\n⟦1⟧\ue0c1 ⟦2⟧to hop into your cot.":
        "⟦0⟧Kalau semuanya udah beres dan kamu mau\ntidur, gerakin ⟦1⟧\ue0c1 ⟦2⟧buat rebahan di\nkasur lipatmu.",
    "⟦0⟧It's your very own ⟦1⟧camping cot⟦2⟧!⟦3⟧ ⟦4⟧You'll\nwant to set it up in your tent before\nyou lie down.\n⟦5⟧Oh, and there are a few packages\nwaiting in your tent as well, hm?⟦6⟧\nJust a few items that might be useful.\n⟦7⟧To open packages and use the things\ninside, press ⟦8⟧\ue0a0⟦9⟧.⟦10⟧⟦11⟧And when you're ready, you can\nmove ⟦12⟧\ue0c1 ⟦13⟧to crawl into bed.":
        "⟦0⟧Ini ⟦1⟧kasur lipat kemah⟦2⟧ buatmu!⟦3⟧ ⟦4⟧Pasang\ndulu di dalam tenda sebelum kamu rebahan.\n⟦5⟧Oh, ada beberapa paket juga yang udah\nnunggu di dalam tendamu, hm?⟦6⟧\nBeberapa barang yang lumayan berguna.\n⟦7⟧Buat buka paket dan pakai isinya, tekan\n⟦8⟧\ue0a0⟦9⟧.⟦10⟧⟦11⟧Kalau udah siap tidur, gerakin\n⟦12⟧\ue0c1 ⟦13⟧buat naik ke kasur.",
    "⟦0⟧Of course. ⟦1⟧You work hard and you\nplay hard, hm? ⟦2⟧By all means,\ncarry on!":
        "⟦0⟧Tentu aja. ⟦1⟧Kerja keras, main juga harus\nseru ya, hm? ⟦2⟧Silakan, lanjut aja!",
    "⟦0⟧⟦1⟧⟦2⟧⟦3⟧\n⟦4⟧⟦5⟧⟦6⟧⟦7⟧⟦8⟧What a great name! Just rolls off the\ntongue.⟦9⟧ Thank you for offering such\na wonderful idea to the group.":
        "⟦0⟧⟦1⟧⟦2⟧⟦3⟧\n⟦4⟧⟦5⟧⟦6⟧⟦7⟧⟦8⟧Namanya keren banget! Enak banget\ndiucapinnya.⟦9⟧ Makasih ya udah kasih ide\nsebagus ini!",
    "⟦0⟧⟦1⟧,⟦2⟧⟦3⟧ will you be\nheading back to your tent soon?⟦4⟧⟦5⟧You've had quite the long day!⟦6⟧\nAfter you wake up tomorrow,⟦7⟧\nplease stop by ⟦8⟧Resident Services⟦9⟧.\n⟦10⟧Ah, ⟦11⟧⟦12⟧Resident Services⟦13⟧⟦14⟧ is this tent\nright near me!":
        "⟦0⟧⟦1⟧,⟦2⟧⟦3⟧ bentar lagi mau balik ke tenda ya?⟦4⟧⟦5⟧Hari ini pasti melelahkan banget!⟦6⟧\nBesok habis bangun tidur,⟦7⟧\nmampir ke ⟦8⟧Resident Services⟦9⟧ ya.\n⟦10⟧Oh ya, ⟦11⟧⟦12⟧Resident Services⟦13⟧⟦14⟧ itu tenda\nyang di sebelahku ini!",

    # ---- Prologue 4: Villager FreeTalk & Tent Helping ------------------------
    "⟦0⟧I feel like I'm on vacation⟦1⟧⟦2⟧\n⟦3⟧but we actually get to LIVE\nhere, ⟦4⟧!":
        "⟦0⟧Berasa lagi liburan banget⟦1⟧⟦2⟧\n⟦3⟧padahal kita beneran bakal TINGGAL\ndi sini, ⟦4⟧!",
    "⟦0⟧Gathering can be a tough workout.⟦1⟧\nJust pace yourself ⟦2⟧and get what you\nneed.⟦3⟧ ⟦4⟧You got this, ⟦5⟧!":
        "⟦0⟧Ngumpulin bahan itu lumayan bikin capek.⟦1⟧\nAtur ritmemu aja ⟦2⟧dan ambil seperlunya.⟦3⟧\n⟦4⟧Kamu pasti bisa, ⟦5⟧!",
    "⟦0⟧Sitting around a campfire with cups\nof ⟦1⟧ juice⟦2⟧⟦3⟧ It almost feels like\nwe're family.⟦4⟧ ⟦5⟧You can call me \"bro\"!":
        "⟦0⟧Nongkrong bareng di api unggun sambil\nminum jus ⟦1⟧⟦2⟧⟦3⟧ Udah berasa kayak\nkeluarga aja.⟦4⟧ ⟦5⟧Panggil aku \"bro\" aja!",
    "⟦0⟧I'm gonna go big on settin' up this\nplaza.⟦1⟧ ⟦2⟧No way I'm gonna let you\nshow me up, ⟦3⟧!":
        "⟦0⟧Aku bakal all-out nyiapin plaza ini.⟦1⟧\n⟦2⟧Nggak bakal aku biarin kalah keren sama\nkamu, ⟦3⟧!",
    "⟦0⟧Way to GET those materials!⟦1⟧\nThat campfire is gonna be\ncracklin' in no time, ⟦2⟧!":
        "⟦0⟧Mantap banget ngumpulin bahannya!⟦1⟧\nApi unggunnya bentar lagi bakal nyala\nmeriah nih, ⟦2⟧!",
    "Awesome! ⟦0⟧From now on, this won't\nbe just anywhere on the island.⟦1⟧\nIt's gonna be my home sweet home!":
        "Mantap! ⟦0⟧Mulai sekarang, ini bukan lagi\nsekadar tempat biasa di pulau ini.⟦1⟧\nIni bakal jadi rumah nyamanku!",
    "⟦0⟧Yeah, good call. ⟦1⟧Gotta put my best\nfoot forward and all that junk.⟦2⟧ ⟦3⟧I'll\nkeep thinkin' on it.":
        "⟦0⟧Iya juga sih, bener. ⟦1⟧Harus kasih yang\nterbaik dari awal nih.⟦2⟧ ⟦3⟧Aku pikirin lagi\ndeh.",
    "⟦0⟧Whoa, for real? ⟦1⟧You're gonna pick\nout the perfect spot FOR me?!⟦2⟧⟦3⟧You'd do that for someone you just\nmet? ⟦4⟧⟦5⟧Y'know, you're alright,\n⟦6⟧.⟦7⟧⟦8⟧In that case⟦9⟧⟦10⟧here ya go. ⟦11⟧⟦12⟧It's your\nshow now, ⟦13⟧!":
        "⟦0⟧Wah, seriusan? ⟦1⟧Kamu mau pilihin tempat\npaling pas BUAT aku?!⟦2⟧⟦3⟧Kamu mau lakuin itu buat orang yang baru\nketemu? ⟦4⟧⟦5⟧Asik banget sih kamu, ⟦6⟧.⟦7⟧⟦8⟧Kalau gitu⟦9⟧⟦10⟧ini tendanya. ⟦11⟧⟦12⟧Kuserahin\nsemuanya ke kamu ya, ⟦13⟧!",
    "Alright! ⟦0⟧Looks like we have a winner!⟦1⟧\nI'm gonna put down stakes right here\nand never look back, ⟦2⟧!":
        "Sip! ⟦0⟧Udah ketemu nih lokasi juaranya!⟦1⟧\nAku bakal pasang tenda di sini dan nggak\nbakal nyesel, ⟦2⟧!",
    "⟦0⟧Don't tell me you already helped\n⟦1⟧ out too?⟦2⟧⟦3⟧⟦4⟧You're like⟦5⟧⟦6⟧like⟦7⟧⟦8⟧⟦9⟧⟦10⟧⟦11⟧a true champion!⟦12⟧⟦13⟧I just got here, so I don't have\nanything ready, ⟦14⟧⟦15⟧but I'm gonna reward\nyou for this once I'm settled in.\n⟦16⟧Well,⟦17⟧ looks like it's time to sprint\nback to the ⟦18⟧plaza⟦19⟧, ⟦20⟧!":
        "⟦0⟧Jangan bilang kamu udah bantuin ⟦1⟧\njuga?!⟦2⟧⟦3⟧⟦4⟧Kamu tuh kayak⟦5⟧⟦6⟧kayak⟦7⟧⟦8⟧⟦9⟧⟦10⟧⟦11⟧juara sejati!⟦12⟧⟦13⟧Aku baru sampai jadi belum punya apa-apa,⟦14⟧\n⟦15⟧tapi nanti kalau udah beres aku kasih\nhadiah ya!\n⟦16⟧Oke,⟦17⟧ saatnya lari balik ke ⟦18⟧plaza⟦19⟧, ⟦20⟧!",
    "⟦0⟧My gut tells me this spot is pretty\nawesome⟦1⟧⟦2⟧and my gut IS the\nsmartest part of my bod.⟦3⟧⟦4⟧But do I trust it?⟦5⟧ Or should I pick\nsomewhere else? ⟦6⟧⟦7⟧What do you\nthink,⟦8⟧ ⟦9⟧?":
        "⟦0⟧Firasatku bilang tempat ini keren banget⟦1⟧\n⟦2⟧dan instingku emang bagian paling pintar\ndi tubuhku.⟦3⟧⟦4⟧Tapi percaya nggak ya?⟦5⟧ Atau\ncari tempat lain? ⟦6⟧⟦7⟧Gimana menurutmu,⟦8⟧ ⟦9⟧?",
    "⟦0⟧Finding me a place to live⟦1⟧⟦2⟧wow,\nthanks for spotting for me,\n⟦3⟧!":
        "⟦0⟧Udah nyariin aku tempat tinggal⟦1⟧⟦2⟧wah,\nmakasih banget udah bantuin aku, ⟦3⟧!",

    # ---- Trailing 'first' -> 'dulu' fixes (Prologue + Special/Villager NPCs) -
    "⟦0⟧Excuse me!⟦1⟧ ⟦2⟧I highly recommend\npicking up your tent from either\n⟦3⟧Timmy ⟦4⟧or ⟦5⟧Tommy ⟦6⟧first!":
        "⟦0⟧Permisi!⟦1⟧ ⟦2⟧Saran aku, mending ambil\ntendamu di ⟦3⟧Timmy ⟦4⟧atau ⟦5⟧Tommy ⟦6⟧dulu!",
    "⟦0⟧Excuse me!⟦1⟧ ⟦2⟧I want to make sure we\nget off to a great start, so would\nyou mind talking to me first?":
        "⟦0⟧Permisi!⟦1⟧ ⟦2⟧Aku mau pastiin awal kita di\nsini lancar, jadi bisa ngobrol sama aku\ndulu?",
    "⟦0⟧Excuse me! ⟦1⟧Would you mind\nparticipating in a short orientation\nfirst?⟦2⟧⟦3⟧ It will be quite useful, hm?":
        "⟦0⟧Permisi! ⟦1⟧Mau ikut orientasi singkat\ndulu?⟦2⟧⟦3⟧ Lumayan berguna kok, hm?",
    "⟦0⟧Hey, ⟦1⟧, it's been a\nwhile, huh?⟦2⟧⟦3⟧ If you're here to\nwork,⟦4⟧ ⟦5⟧go see ⟦6⟧Lottie ⟦7⟧first!":
        "⟦0⟧Hei, ⟦1⟧, udah lama nggak ketemu ya?⟦2⟧⟦3⟧\nKalau kamu ke sini buat kerja,⟦4⟧ ⟦5⟧temui\n⟦6⟧Lottie ⟦7⟧dulu ya!",
    "⟦0⟧Hi! This is ⟦1⟧!⟦2⟧⟦3⟧Well, I⟦4⟧⟦5⟧ What?⟦6⟧⟦7⟧ A hotel VIP room just\nfor me?!⟦8⟧⟦9⟧How could I possibly say no to that?⟦10⟧⟦11⟧I need to hand off some of my office\nwork first.⟦12⟧ ⟦13⟧But I'll head out as soon\nas I can get away!":
        "⟦0⟧Hai! Ini ⟦1⟧!⟦2⟧⟦3⟧Hmm, aku⟦4⟧⟦5⟧ Apa?⟦6⟧⟦7⟧ Kamar VIP\nhotel khusus buat aku?!⟦8⟧⟦9⟧Mana mungkin aku\nnolak!⟦10⟧⟦11⟧Aku perlu serahin kerjaan kantorku\ndulu.⟦12⟧ ⟦13⟧Begitu beres aku langsung meluncur!",
    "⟦0⟧Thank you so much! ⟦1⟧⟦2⟧Sorry to be a\npest about it, but I think this is\nbest for everyone.⟦3⟧⟦4⟧Um, would you mind if I had a heart-\nto-heart with ⟦5⟧\nfirst? ⟦6⟧I'll meet you at the office.":
        "⟦0⟧Makasih banyak! ⟦1⟧⟦2⟧Maaf ya jadi ngerepotin,\ntapi menurutku ini yang terbaik buat\nsemuanya.⟦3⟧⟦4⟧Um, boleh nggak aku ngobrol\ndari hati ke hati sama ⟦5⟧ dulu?⟦6⟧ Nanti aku\nketemu kamu di kantor.",
    "⟦0⟧The sequel to this game I've been\nwaiting on for FOREVER\n⟦1⟧⟦2⟧is finally out!⟦3⟧⟦4⟧Rad Samurai Driver 9 is, just, ⟦5⟧WOW.\nWhen I'm playing it, I just forget\nwhat time it is!⟦6⟧⟦7⟧But nobody else is going to help\nthat samurai race those gyroids,\n⟦8⟧so it's up to me!⟦9⟧⟦10⟧Just⟦11⟧need a⟦12⟧nap⟦13⟧⟦14⟧first⟦15⟧⟦16⟧":
        "⟦0⟧Sekuel game yang udah aku tunggu-tunggu\nSELAMANYA ⟦1⟧⟦2⟧akhirnya rilis juga!⟦3⟧⟦4⟧Rad\nSamurai Driver 9 tuh beneran ⟦5⟧WOW banget.\nKalau udah main, aku sampai lupa waktu!⟦6⟧⟦7⟧\nNggak ada lagi yang bakal bantuin samurai\nitu balapan lawan gyroids,⟦8⟧ jadi terserah\naku!⟦9⟧⟦10⟧Cuma⟦11⟧perlu⟦12⟧tidur siang⟦13⟧⟦14⟧dulu⟦15⟧⟦16⟧",
    '⟦0⟧Your invitation makes me happy,⟦1⟧ ⟦2⟧but\nI don\'t think I\'m ready for that type\nof commitment yet.⟦3⟧⟦4⟧I\'d want to truly understand the\ndeeper meaning of the name\n"⟦5⟧" first⟦6⟧\n⟦7⟧So how about you just invite me\nback here sometime⟦8⟧ and we\'ll\ntake it from there?':
        '⟦0⟧Undanganmu bikin aku senang,⟦1⟧ ⟦2⟧tapi kayaknya\naku belum siap buat komitmen sejauh itu.⟦3⟧⟦4⟧\nAku mau beneran paham dulu makna mendalam\ndari nama "⟦5⟧"⟦6⟧\n⟦7⟧Gimana kalau kamu undang aku lagi\nkapan-kapan⟦8⟧, nanti kita lihat lagi?',
    "⟦0⟧You know, I really let myself get\ncarried away with ⟦1⟧.⟦2⟧\nShe can be⟦3⟧a lot.\n⟦4⟧But I should swallow my pride and\ngo apologize to her.⟦5⟧⟦6⟧Maybe I'll swallow some\n⟦7⟧ first, with\na little ⟦8⟧⟦9⟧":
        "⟦0⟧Tahu nggak, aku tadi beneran kebawa emosi\nsama ⟦1⟧.⟦2⟧ Dia emang kadang⟦3⟧agak berlebihan.\n⟦4⟧Tapi aku harus turunin gengsi dan minta\nmaaf ke dia.⟦5⟧⟦6⟧Mungkin aku makan sedikit\n⟦7⟧ dulu, sama sedikit ⟦8⟧⟦9⟧",

    # ---- Revision 2 (v1.1): Keyboard, UI Homonyms, Layout Overflow & Polish --
    "You can't change this! This can be seen by others\nduring local/online play, so pick an appropriate name.":
        "Nggak bisa diubah lagi! Bisa dilihat pemain\nlain saat lokal/online, pilih yang pas ya.",
    "You cannot change your birthday later. People you\ndon't know might see this during local or online play.":
        "Tanggal lahir nggak bisa diubah lagi, dan bisa\ndilihat orang lain saat main lokal/online.",
    "Suggest a name for the island!": "Kasih usul nama pulau ini!",
    "Enter a Doze Code.": "Masukkan Doze Code.",
    "Name this transformation outfit!": "Kasih nama outfit transformasi ini!",
    "Lay Path": "Pasang Jalan",
    "Place Item": "Taruh Barang",
    "Hang on Wall": "Gantung di Dinding",
    "Hang on Cliff": "Gantung di Tebing",
    "Plant 1": "Tanam 1",
    "Bury 1": "Kubur 1",
    "Withdraw Request": "Batalkan Permintaan",
    "Return Outfit": "Kembalikan Outfit",
    "Set Next to Cliff": "Pasang di Sebelah Tebing",
    "Passport Photo": "Foto Passport",
    "Display on Ground": "Pajang di Tanah",
    "Display Here": "Pajang di Sini",
    "Place Nearby": "Taruh di Dekat Sini",
    "Place As Is": "Taruh Apa Adanya",
    "Rotate and Place": "Putar & Taruh",
    "Place in Pocket": "Taruh di Kantong",
    "Store in Pocket": "Simpan di Kantong",
    "Place in Storage": "Simpan ke Storage",
    "Put in Storage": "Simpan ke Storage",
    "End Party": "Akhiri Pesta",
    "Begin Party": "Mulai Pesta",
    "Update Page": "Perbarui Halaman",
    "Display List": "Tampilkan Daftar",
    "Display Map": "Tampilkan Peta",
    "Undo": "Urungkan",
    "Retake": "Foto Ulang",
    "Retake.": "Foto ulang.",
    "Confirm.": "Oke.",
    "Rewrite": "Tulis Ulang",
    "Unfollow": "Batal Ikuti",
    "Starting\nDescent": "Mulai\nMendarat",
    "Airline": "Maskapai",
    "Cheating": "Curang / Cheat",
    "Throttle": "Gas",
    "Grab post": "Pegang tiang",
    "Swing hammer": "Ayun palu",
    "Steer": "Kemudikan",
    "Attack": "Serang",
    "Shift weight right": "Geser beban ke kanan",
    "River (Mouth)": "Muara Sungai",
    "River": "Sungai",
    "Switch 2 Edition": "Switch 2 Edition",
    "Divine friendship with whom?": "Ramal persahabatan sama siapa?",
    "Villager": "Villager",
    "Who is this going to?": "Mau dikirim ke siapa?",
    "Holding this card for ⟦0⟧.": "Menyimpan kartu ini buat ⟦0⟧.",
    "Start fresh.": "Mulai dari awal.",
    "From ⟦0⟧ on\n⟦1⟧": "Dari ⟦0⟧ di\n⟦1⟧",
    "Dear ⟦0⟧,": "Buat ⟦0⟧,",
    "Sort: ⟦0⟧Alphabetical⟦1⟧": "Urutkan: ⟦0⟧Abjad⟦1⟧",
    "Sort: ⟦0⟧Order obtained⟦1⟧": "Urutkan: ⟦0⟧Urutan didapat⟦1⟧",
    "Sort: ⟦0⟧Order created⟦1⟧": "Urutkan: ⟦0⟧Urutan dibuat⟦1⟧",
    "Sort: ⟦0⟧Played together⟦1⟧": "Urutkan: ⟦0⟧Pernah main bareng⟦1⟧",
    "Sort: ⟦0⟧Mailed card⟦1⟧": "Urutkan: ⟦0⟧Kartu terkirim⟦1⟧",
    "Miles+ Only": "Khusus Miles+",
    "Ingredients (Have/Need)": "Bahan (Punya/Butuh)",
    "Materials (Have/Need)": "Bahan (Punya/Butuh)",
    "Missing ingredients...": "Bahan kurang...",
    "Craft it!": "Craft!",
    "Best Friends List": "Daftar Best Friends",
    "Custom Design Name": "Nama Custom Design",
    "Pro Designs": "PRO Designs",
    "Creator ID": "Creator ID",
    "Your Creator ID": "Creator ID-mu",
    "Paradise Planning Clients": "Klien Paradise Planning",
    "Save Data Settings": "Pengaturan Save Data",
    "Backups - Not Set": "Backup - Belum Diatur",
    "Backups - Disabled": "Backup - Nonaktif",
    "Backups - Enabled": "Backup - Aktif",
    "Offline": "Offline",
    "You do not have any active\nBest Friend requests.": "Belum ada permintaan Best Friends\nyang aktif.",
    "Keyboard": "Keyboard",
    "Fishing Tourney! Ready, set, fish!": "Fishing Tourney! Siap, mulai mancing!",
    "Reel it in! The Fishing Tourney is over!": "Angkat pancingmu! Fishing Tourney selesai!",
    "Animal Crossing: New Horizons\nDevelopment Staff": "Animal Crossing: New Horizons\nTim Pengembang",
    "Push \ue0c0 up to stand up straight.": "Dorong \ue0c0 ke atas untuk berdiri tegak.",
    "My Profile": "Profilku",
    "Resident Rep.": "Resident Rep.",
    "Occupied by": "Ditempati oleh",
    "Creator": "Pembuat",
}

# Context-sensitive overrides applied per MSBT file during build (prevents homonym collisions!).
# Maps (msbt_filename, source_template) -> target_template.
FILE_SPECIFIC_OVERRIDES = {
    # Keyboard buttons (must be short & accurate, while Nook Miles title 'Space' stays 'Antariksa')
    ("ETC_Swkbd.msbt", "Space"): "Spasi",
    ("ETC_Swkbd.msbt", "Confirm"): "OK",
    ("Swkbd/Footer/Footer.msbt", "Confirm"): "OK",
    ("NookMilage/NookMilage_Keyword_Noun.msbt", "Space"): "Antariksa",
    ("NookMilage/NookMilage_Keyword_Noun_List.msbt", "Space"): "Antariksa",
    # UI homonyms that have different meanings in other files
    ("MainScreen.msbt", "Light"): "Lampu",
    ("Interior.msbt", "Store"): "Simpan",
    ("MyDesignExchInfo.msbt", "Type"): "Jenis",
    ("KeyGuide.msbt", "Present"): "Hadiah",
    ("KeyGuide.msbt", "End"): "Selesai",
    ("Videogame.msbt", "Offense"): "Menyerang",
    ("Videogame.msbt", "Pass"): "Oper",
    ("ConstructionPortfolioMyColorDialog.msbt", "Aqua"): "Aqua",
    ("SwkbdTextAreaHospitalDonation.msbt", "To Go"): "Sisa Target",
    ("Sonkatsu.msbt", "Miles"): "Miles",
    ("WorkBenchRemakeSelectAlp.msbt", "Order"): "Pesan",
    # Compact month abbreviations inside Critterpedia (MenuBookDetail.msbt)
    ("MenuBookDetail.msbt", "Jan."): "Jan",
    ("MenuBookDetail.msbt", "Feb."): "Feb",
    ("MenuBookDetail.msbt", "Mar."): "Mar",
    ("MenuBookDetail.msbt", "Apr."): "Apr",
    ("MenuBookDetail.msbt", "May"): "Mei",
    ("MenuBookDetail.msbt", "June"): "Jun",
    ("MenuBookDetail.msbt", "July"): "Jul",
    ("MenuBookDetail.msbt", "Aug."): "Agu",
    ("MenuBookDetail.msbt", "Sept."): "Sep",
    ("MenuBookDetail.msbt", "Oct."): "Okt",
    ("MenuBookDetail.msbt", "Nov."): "Nov",
    ("MenuBookDetail.msbt", "Dec."): "Des",
}


def apply_polish() -> None:
    db = tp.TranslationDB(tp.DB_PATH)
    rows = []
    skipped = 0
    for src, tgt in POLISHED_OVERRIDES.items():
        fixed, ok = tp.normalize_and_validate_tags(src, tgt)
        if not ok:
            print(f"SKIP tag mismatch: {src[:60]!r}")
            skipped += 1
            continue
        rows.append((src, fixed, "gemini"))
    db.put_many(rows, overwrite_priority=True)
    db.close()
    print(f"Applied {len(rows)} curated casual UI/intro overrides ({skipped} skipped).")


if __name__ == "__main__":
    apply_polish()
