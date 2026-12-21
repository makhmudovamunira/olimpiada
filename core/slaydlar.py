"""O'quv materiallari: har fan va har sinf uchun 1-yarim yillik mavzular bo'yicha slaydlar.

Har bir to'plam: [(sarlavha, html), ...]. Muqova slaydi avtomatik qo'shiladi (slayd_html).
HTML ichida: <div class="misol"> — misol, <div class="savol"> — «O'ylab ko'ring», <p class="katta"> — katta yozuv.
"""

FAN_NOMI = {
    "matematika": ("Matematika", "🔢"),
    "ona_tili": ("Ona tili", "📖"),
    "ingliz": ("Ingliz tili", "🇬🇧"),
    "tabiiy": ("Tabiiy fan", "🌿"),
    "informatika": ("Informatika", "💻"),
}

SLAYDLAR = {
    # ======================== MATEMATIKA ========================
    ("matematika", 1): [
        ("Sonlar: 1 dan 10 gacha", """<p class="katta">0 1 2 3 4 5 6 7 8 9 10</p>
<ul><li>Har bir keyingi son oldingisidan <b>1 ta ko'p</b>.</li><li><b>0</b> – «hech narsa yo'q» degani.</li></ul>
<div class="misol">🍎🍎🍎 – 3 ta olma &nbsp;&nbsp; 🍐🍐🍐🍐🍐 – 5 ta nok</div>"""),
        ("Sonlarni taqqoslash", """<p class="katta">7 &gt; 5 &nbsp;&nbsp; 3 &lt; 8 &nbsp;&nbsp; 4 = 4</p>
<ul><li><b>&gt;</b> – «katta», <b>&lt;</b> – «kichik», <b>=</b> – «teng».</li>
<li>Belgining ochiq tomoni doim <b>katta son</b> tomonga qaraydi.</li></ul>
<div class="savol">Qaysi belgi qo'yiladi: 6 … 9 ?</div>"""),
        ("Qo'shish", """<p class="katta">3 + 2 = 5</p>
<ul><li>Qo'shganda narsalar <b>ko'payadi</b>.</li><li>Qo'shiluvchilarning o'rni almashsa, natija o'zgarmaydi: 2 + 3 = 5.</li></ul>
<div class="misol">🐤🐤🐤 + 🐤🐤 = 5 ta jo'ja</div>"""),
        ("Ayirish", """<p class="katta">6 − 2 = 4</p>
<ul><li>Ayirganda narsalar <b>kamayadi</b>.</li><li>Sondan 0 ni ayirsak, o'zi qoladi: 5 − 0 = 5.</li></ul>
<div class="misol">🎈🎈🎈🎈🎈🎈 – 6 ta shardan 2 tasi uchib ketdi. Qoldi: 4 ta.</div>"""),
        ("Geometrik shakllar", """<div class="ikki"><ul>
<li>⚪ <b>Doira</b> – burchagi yo'q</li><li>🔺 <b>Uchburchak</b> – 3 ta burchak</li></ul><ul>
<li>🟥 <b>Kvadrat</b> – 4 ta teng tomon</li><li>▭ <b>To'g'ri to'rtburchak</b> – 4 ta burchak</li></ul></div>
<div class="savol">Atrofingizdan doira va kvadrat shaklidagi narsalarni toping.</div>"""),
        ("Masala yechamiz", """<p>Savatda <b>4 ta</b> olma bor edi. Oyim yana <b>3 ta</b> olma qo'ydi. Savatda nechta olma bo'ldi?</p>
<p class="katta">4 + 3 = 7</p><p>Javob: <b>7 ta olma</b>.</p>
<div class="savol">Daraxtda 6 ta qush bor edi. 2 tasi uchib ketdi. Nechta qush qoldi?</div>"""),
    ],
    ("matematika", 2): [
        ("O'nliklar va birliklar", """<p class="katta">47 = 4 o'nlik + 7 birlik</p>
<ul><li>Ikki xonali sonda chapdagi raqam – <b>o'nliklar</b>, o'ngdagisi – <b>birliklar</b>.</li>
<li>10 ta birlik = 1 o'nlik.</li></ul>
<div class="misol">5 ta o'nlik va 8 ta birlik → <b>58</b></div>"""),
        ("Ikki xonali sonlarni qo'shish", """<p class="katta">36 + 27 = 63</p>
<ol><li>Birliklar: 6 + 7 = 13 → <b>3</b> ni yozamiz, 1 o'nlik «xotirada».</li>
<li>O'nliklar: 3 + 2 + 1 = <b>6</b>.</li></ol>
<div class="savol">Hisoblang: 48 + 25</div>"""),
        ("Ayirish", """<p class="katta">80 − 34 = 46</p>
<ul><li>Birliklardan boshlaymiz: 0 dan 4 ni ayirib bo'lmaydi → 1 o'nlikni «qarz» olamiz: 10 − 4 = <b>6</b>.</li>
<li>O'nliklar: 7 − 3 = <b>4</b>.</li></ul>
<div class="misol">Tekshirish: 46 + 34 = 80 ✔</div>"""),
        ("Uzunlik o'lchovlari", """<table><tr><th>1 dm</th><td>10 sm</td></tr><tr><th>1 m</th><td>10 dm = 100 sm</td></tr></table>
<p>Chizg'ich bilan santimetrda, ruletka bilan metrda o'lchaymiz.</p>
<div class="misol">4 dm 5 sm = 40 sm + 5 sm = <b>45 sm</b></div>"""),
        ("Perimetr", """<p><b>Perimetr</b> – shakl barcha tomonlari uzunliklarining yig'indisi.</p>
<ul><li>Kvadrat: tomoni × 4</li><li>To'g'ri to'rtburchak: bo'yi + eni + bo'yi + eni</li></ul>
<div class="misol">Kvadrat tomoni 6 sm → 6 + 6 + 6 + 6 = <b>24 sm</b></div>"""),
        ("Vaqt: soat va daqiqa", """<p class="katta">1 soat = 60 daqiqa</p>
<ul><li>Kichik mil – <b>soatni</b>, katta mil – <b>daqiqani</b> ko'rsatadi.</li><li>Yarim soat = 30 daqiqa.</li></ul>
<div class="misol">Multfilm 4:00 da boshlanib, 2 soat 30 daqiqa davom etdi → <b>6:30</b> da tugadi.</div>"""),
        ("Masala yechish tartibi", """<ol><li>Masalani diqqat bilan o'qing.</li><li>Nima ma'lum, nimani topish kerak – ajrating.</li>
<li>Amalni tanlang: ko'paydimi (+) yoki kamaydimi (−)?</li><li>Hisoblang va javobni yozing.</li></ol>
<div class="savol">Lolada 18 ta qalam bor, Anvarda undan 5 ta kam. Anvarda nechta?</div>"""),
    ],
    ("matematika", 3): [
        ("Uch xonali sonlar", """<p class="katta">604 = 6 yuzlik + 0 o'nlik + 4 birlik</p>
<table><tr><th>Yuzliklar</th><th>O'nliklar</th><th>Birliklar</th></tr><tr><td>6</td><td>0</td><td>4</td></tr></table>
<div class="misol">1000 ichidagi eng katta son – 999, eng kichik uch xonali son – 100.</div>"""),
        ("Ko'paytirish jadvali", """<p>Ko'paytirish – bir xil sonlarni qo'shishning qisqa yo'li:</p>
<p class="katta">4 + 4 + 4 = 4 × 3 = 12</p>
<ul><li>7 × 8 = 56 &nbsp; 6 × 9 = 54 &nbsp; 8 × 8 = 64</li><li>Ko'paytuvchilarning o'rni almashsa, natija o'zgarmaydi.</li></ul>"""),
        ("Bo'lish", """<p>Bo'lish – ko'paytirishga teskari amal.</p>
<p class="katta">56 : 8 = 7, chunki 7 × 8 = 56</p>
<div class="misol">12 ta konfetni 3 bolaga teng bo'lamiz: 12 : 3 = <b>4 tadan</b></div>"""),
        ("Amallar tartibi", """<ol><li>Avval <b>qavs</b> ichidagi amal.</li><li>Keyin <b>ko'paytirish</b> va <b>bo'lish</b>.</li>
<li>Oxirida <b>qo'shish</b> va <b>ayirish</b>.</li></ol>
<div class="misol">48 + 6 × 7 = 48 + 42 = <b>90</b> &nbsp;(378 emas!)</div>"""),
        ("Noma'lumni topish", """<ul><li>x + 5 = 12 → x = 12 − 5 = <b>7</b></li><li>x − 26 = 38 → x = 38 + 26 = <b>64</b></li>
<li>x : 6 = 9 → x = 9 × 6 = <b>54</b></li></ul>
<div class="savol">x × 8 = 64 bo'lsa, x nechaga teng?</div>"""),
        ("Sonning ulushi", """<p>Sonning <b>yettidan bir</b> qismini topish uchun uni 7 ga bo'lamiz.</p>
<p class="katta">63 : 7 = 9</p>
<div class="misol">Kitob 240 betli. Yarmi – 240 : 2 = <b>120 bet</b></div>"""),
        ("Bir necha amalli masalalar", """<p>Bir qutida 8 ta qalam bor. 5 ta qutidan 12 ta qalam olindi. Nechta qoldi?</p>
<ol><li>Jami: 8 × 5 = 40</li><li>Qoldi: 40 − 12 = <b>28</b></li></ol>
<div class="savol">Har bir qadamda «nimani topdim?» deb so'rang.</div>"""),
    ],
    ("matematika", 4): [
        ("Ko'p xonali sonlar", """<p class="katta">45 608</p>
<p>«Qirq besh ming olti yuz sakkiz»: <b>45</b> ming va <b>608</b> birlik.</p>
<ul><li>Sonni o'qishda o'ngdan 3 tadan ajratamiz: birliklar sinfi, minglar sinfi.</li></ul>
<div class="misol">24 387 sonida minglar xonasida <b>4</b> raqami turibdi.</div>"""),
        ("Ustun shaklida qo'shish va ayirish", """<p class="katta">4 308 + 2 795 = 7 103</p>
<ul><li>Sonlarni xonalarni xona ostiga yozamiz.</li><li>Birliklardan boshlab hisoblaymiz, 10 dan oshsa – keyingi xonaga 1 o'tkazamiz.</li></ul>
<div class="savol">6 405 − 2 718 = ?</div>"""),
        ("Ko'paytirish va bo'lish", """<ul><li>125 × 4 = <b>500</b></li><li>810 : 9 = <b>90</b></li><li>x × 7 = 4 200 → x = 4 200 : 7 = <b>600</b></li></ul>
<div class="misol">Tekshirish: 600 × 7 = 4 200 ✔</div>"""),
        ("O'lchov birliklari", """<table><tr><th>1 km</th><td>1 000 m</td><th>1 kg</th><td>1 000 g</td></tr>
<tr><th>1 soat</th><td>60 daqiqa</td><th>1 sutka</th><td>24 soat</td></tr></table>
<div class="misol">3 kg 50 g = 3 000 g + 50 g = <b>3 050 g</b></div>"""),
        ("Yuz", """<p><b>Yuz</b> – shakl egallagan joy. Kvadrat santimetrda (sm²) o'lchanadi.</p>
<ul><li>To'g'ri to'rtburchak yuzi = bo'yi × eni</li><li>Kvadrat yuzi = tomoni × tomoni</li></ul>
<div class="misol">15 sm × 8 sm = <b>120 sm²</b></div>"""),
        ("Tezlik, vaqt, masofa", """<p class="katta">masofa = tezlik × vaqt</p>
<ul><li>Mashina 3 soatda 210 km yurdi → tezligi 210 : 3 = 70 km/soat.</li><li>5 soatda: 70 × 5 = <b>350 km</b>.</li></ul>
<div class="savol">Velosipedchi soatiga 14 km yursa, 4 soatda qancha yo'l bosadi?</div>"""),
        ("Sonning qismini topish", """<p>480 ning <b>to'rtdan uch</b> qismi:</p>
<ol><li>480 : 4 = 120 (bitta qism)</li><li>120 × 3 = <b>360</b> (uchta qism)</li></ol>
<div class="savol">640 ning beshdan ikki qismini toping.</div>"""),
    ],

    # ======================== ONA TILI ========================
    ("ona_tili", 1): [
        ("Tovush va harf", """<ul><li><b>Tovushni</b> eshitamiz va aytamiz.</li><li><b>Harfni</b> ko'ramiz va yozamiz.</li></ul>
<p class="katta">Tovush 👂 &nbsp; Harf 👀</p>
<div class="misol">«ot» so'zida 2 ta tovush bor: [o] va [t].</div>"""),
        ("Unli tovushlar", """<p class="katta">a &nbsp; o &nbsp; u &nbsp; e &nbsp; i &nbsp; o'</p>
<ul><li>Unli tovushlarni cho'zib aytish mumkin: aaa, ooo.</li><li>Ularni aytganda havo erkin chiqadi.</li></ul>
<div class="savol">«ona» so'zida qaysi unlilar bor?</div>"""),
        ("Undosh tovushlar", """<p class="katta">b, d, k, l, m, n, s, t …</p>
<ul><li>Undoshlarni aytganda havo til, tish yoki lablarga to'siladi.</li><li>Undosh unli bilan birga bo'g'in hosil qiladi: <b>ma</b>, <b>to</b>.</li></ul>"""),
        ("Bo'g'in", """<p>So'zda nechta unli bo'lsa, shuncha <b>bo'g'in</b> bor.</p>
<p class="katta">o-na &nbsp; ki-tob &nbsp; gul</p>
<div class="misol">Kaftni iyak ostiga qo'yib, so'zni ayting: iyak necha marta tushsa, shuncha bo'g'in.</div>"""),
        ("So'z", """<ul><li>So'z narsa, odam, hayvon yoki harakatni bildiradi.</li><li>Kim? – <b>ona</b>, <b>bola</b>. Nima? – <b>olma</b>, <b>stol</b>.</li></ul>
<div class="savol">Uyingizdagi narsalarning nomlarini ayting.</div>"""),
        ("Gap", """<p>Gap – tugallangan fikr. Gap <b>bosh harf</b> bilan boshlanadi va oxiriga <b>nuqta</b> qo'yiladi.</p>
<p class="katta">Bolalar o'ynayapti.</p>
<div class="savol">Rasmga qarab bitta gap tuzing.</div>"""),
    ],
    ("ona_tili", 2): [
        ("Alifbo", """<p>O'zbek alifbosida <b>29 ta</b> harf bor (sh, ch, ng, o', g' bilan).</p>
<p class="katta">A B D E F G H I J K L M N O P …</p>
<div class="misol">Alifbo tartibi: anor, behi, olma, uzum</div>"""),
        ("Unli va undosh tovushlar", """<div class="ikki"><div><b>Unlilar (6 ta):</b><br>a, o, u, e, i, o'</div><div><b>Undoshlar:</b><br>b, d, f, g, h, j, k, l, m …</div></div>
<div class="misol">«Shamol» so'zida 5 ta tovush: [sh] [a] [m] [o] [l]</div>"""),
        ("Bo'g'in ko'chirish", """<ul><li>So'z qatordan qatorga <b>bo'g'in bo'yicha</b> ko'chiriladi.</li><li>Bitta harfni qatorda qoldirib bo'lmaydi.</li></ul>
<p class="katta">daf-tar &nbsp; qal-dir-g'och</p>"""),
        ("Kim? Nima?", """<div class="ikki"><div><b>Kim?</b><br>o'qituvchi, ona, Ali</div><div><b>Nima?</b><br>daraxt, qalam, mushuk</div></div>
<div class="savol">«Kitob», «singlim», «daftar» – qaysi biri «kim?» so'rog'iga javob beradi?</div>"""),
        ("Nima qildi? Qanday?", """<ul><li><b>Nima qildi?</b> – harakat: yugurdi, yozdi, kuldi.</li><li><b>Qanday?</b> – belgi: shirin, katta, chiroyli.</li></ul>
<div class="misol">Shirin (qanday?) olma pishdi (nima qildi?).</div>"""),
        ("Gap turlari", """<ul><li><b>Darak gap</b> – xabar beradi: Bahor keldi<b>.</b></li><li><b>So'roq gap</b> – savol: Bahor keldimi<b>?</b></li>
<li><b>Undov gap</b> – his-hayajon: Qanday go'zal bahor<b>!</b></li></ul>"""),
        ("Bosh harf", """<p>Bosh harf bilan yoziladi:</p><ul><li>gapning birinchi so'zi;</li><li>ismlar: <b>Nodira</b>, <b>Anvar</b>;</li>
<li>shahar, daryo nomlari: <b>Toshkent</b>, <b>Amudaryo</b>.</li></ul>"""),
    ],
    ("ona_tili", 3): [
        ("So'z tarkibi", """<p class="katta">gul + chi = gulchi</p>
<ul><li><b>O'zak</b> – so'zning asosiy qismi (gul).</li><li><b>Qo'shimcha</b> – o'zakka qo'shiladi (-chi, -lar, -ga).</li></ul>
<div class="misol">ish + chi = ishchi &nbsp; kitob + lar = kitoblar</div>"""),
        ("Ot", """<p><b>Ot</b> – narsa, odam, hayvon nomi. «Kim? Nima? Qayer?» so'roqlariga javob beradi.</p>
<p class="katta">daraxt, bola, Buxoro</p><div class="misol">Ko'plik: kitob → kitob<b>lar</b></div>"""),
        ("Sifat", """<p><b>Sifat</b> – belgini bildiradi. «Qanday?» so'rog'iga javob beradi.</p>
<p class="katta">baland tog', qizil olma</p><div class="savol">«Quyosh» so'ziga 3 ta sifat toping.</div>"""),
        ("Son", """<p><b>Son</b> – miqdor yoki tartibni bildiradi.</p><ul><li>Necha? – besh, o'n ikki</li><li>Nechta? – beshta</li><li>Nechanchi? – beshinchi</li></ul>"""),
        ("Fe'l", """<p><b>Fe'l</b> – harakatni bildiradi. «Nima qildi? Nima qilyapti?» so'roqlariga javob beradi.</p>
<p class="katta">o'qidi, yozyapti, o'ynaydi</p>"""),
        ("Ma'nodosh va zid so'zlar", """<div class="ikki"><div><b>Ma'nodosh:</b><br>chiroyli – go'zal<br>botir – jasur</div><div><b>Zid ma'noli:</b><br>issiq – sovuq<br>katta – kichik</div></div>
<div class="savol">«Do'st» so'ziga zid ma'noli so'z qaysi?</div>"""),
        ("Ega va kesim", """<p class="katta">Bola kitob o'qidi.</p>
<ul><li><b>Ega</b> – kim? → bola</li><li><b>Kesim</b> – nima qildi? → o'qidi</li></ul><p>Ega va kesim – gapning bosh bo'laklari.</p>"""),
    ],
    ("ona_tili", 4): [
        ("Turdosh va atoqli otlar", """<div class="ikki"><div><b>Turdosh ot</b> (kichik harf):<br>shahar, daryo, bola</div><div><b>Atoqli ot</b> (bosh harf):<br>Buxoro, Amudaryo, Sardor</div></div>"""),
        ("Kelishiklar", """<table><tr><th>Kelishik</th><th>Qo'shimcha</th><th>Misol</th></tr>
<tr><td>Bosh</td><td>–</td><td>kitob</td></tr><tr><td>Qaratqich</td><td>-ning</td><td>kitobning</td></tr>
<tr><td>Tushum</td><td>-ni</td><td>kitobni</td></tr><tr><td>Jo'nalish</td><td>-ga</td><td>maktabga</td></tr>
<tr><td>O'rin-payt</td><td>-da</td><td>uyda</td></tr><tr><td>Chiqish</td><td>-dan</td><td>bog'dan</td></tr></table>"""),
        ("Olmosh", """<p><b>Olmosh</b> – ot, sifat yoki son o'rnida keladi.</p>
<p class="katta">men, sen, u, biz, siz, ular</p><div class="misol">Ali keldi. <b>U</b> kitob olib keldi.</div>"""),
        ("Fe'l zamonlari", """<ul><li><b>O'tgan zamon:</b> yozdim, o'qidi</li><li><b>Hozirgi zamon:</b> yozyapman</li><li><b>Kelasi zamon:</b> yozaman, o'qiymiz</li></ul>
<div class="savol">«Ertaga kinoga bordim» gapida qanday xato bor?</div>"""),
        ("Uyushiq bo'laklar", """<p>Bir xil so'roqqa javob beradigan, bir xil vazifadagi bo'laklar.</p>
<p class="katta">Bog'da olma, nok va anor pishdi.</p><p>Uyushiq bo'laklar orasiga <b>vergul</b> qo'yiladi.</p>"""),
        ("Undalma", """<p><b>Undalma</b> – kimgadir murojaat qilingan so'z. Vergul bilan ajratiladi.</p>
<p class="katta">Aziz, eshikni yopib qo'y.</p>"""),
        ("Ibora va maqol", """<ul><li><b>Og'zi qulog'ida</b> – juda xursand</li><li><b>Qo'li ochiq</b> – saxiy</li></ul>
<div class="misol">Yetti o'lchab, bir kes. &nbsp; Mehnatning tagi – rohat.</div>"""),
    ],

    # ======================== INGLIZ TILI ========================
    ("ingliz", 1): [
        ("Greetings – Salomlashish", """<table><tr><th>Hello!</th><td>Salom!</td></tr><tr><th>Good morning!</th><td>Xayrli tong!</td></tr>
<tr><th>Goodbye!</th><td>Xayr!</td></tr><tr><th>Thank you!</th><td>Rahmat!</td></tr></table>"""),
        ("Numbers – Sonlar 1–10", """<table><tr><td>1 one</td><td>2 two</td><td>3 three</td><td>4 four</td><td>5 five</td></tr>
<tr><td>6 six</td><td>7 seven</td><td>8 eight</td><td>9 nine</td><td>10 ten</td></tr></table>
<div class="misol">one + two = three</div>"""),
        ("Colours – Ranglar", """<div class="ikki"><ul><li>🔴 red – qizil</li><li>🔵 blue – ko'k</li><li>🟢 green – yashil</li></ul>
<ul><li>🟡 yellow – sariq</li><li>⚫ black – qora</li><li>⚪ white – oq</li></ul></div>"""),
        ("My family – Oilam", """<ul><li>mother – ona, father – ota</li><li>sister – opa/singil, brother – aka/uka</li><li>grandmother – buvi, grandfather – bobo</li></ul>
<div class="savol">This is my mother. Kim haqida gapirilyapti?</div>"""),
        ("Animals – Hayvonlar", """<div class="ikki"><ul><li>🐱 cat – mushuk</li><li>🐶 dog – it</li><li>🐮 cow – sigir</li></ul>
<ul><li>🐴 horse – ot</li><li>🐦 bird – qush</li><li>🐟 fish – baliq</li></ul></div>"""),
        ("School things – O'quv qurollari", """<ul><li>✏️ pencil – qalam, 🖊 pen – ruchka</li><li>📕 book – kitob, 🎒 bag – sumka</li><li>⚽ ball – koptok</li></ul>
<div class="misol">It's a pen. – Bu ruchka.</div>"""),
    ],
    ("ingliz", 2): [
        ("The Alphabet – Alifbo", """<p class="katta">A B C D E F G H I J K L M</p><p class="katta">N O P Q R S T U V W X Y Z</p><p>Ingliz alifbosida <b>26 ta</b> harf bor.</p>"""),
        ("am / is / are", """<ul><li><b>I am</b> a pupil. – Men o'quvchiman.</li><li><b>He / She / It is</b> … </li><li><b>We / You / They are</b> …</li></ul>
<div class="savol">She ___ my sister.</div>"""),
        ("a / an", """<ul><li><b>a</b> – undosh bilan boshlangan so'z oldidan: a cat, a pen</li><li><b>an</b> – unli bilan boshlangan so'z oldidan: an apple, an egg</li></ul>"""),
        ("Ko'plik: -s", """<p class="katta">one cat → three cats</p><ul><li>a dog → dogs</li><li>a bird → birds</li><li>an apple → apples</li></ul>"""),
        ("Questions – Savollar", """<table><tr><th>What's your name?</th><td>My name is Ali.</td></tr><tr><th>How old are you?</th><td>I'm eight.</td></tr>
<tr><th>How are you?</th><td>I'm fine, thank you.</td></tr></table>"""),
        ("Fruits – Mevalar", """<div class="ikki"><ul><li>🍎 apple – olma</li><li>🍌 banana – banan</li></ul><ul><li>🍐 pear – nok</li><li>🍊 orange – apelsin</li></ul></div>
<div class="savol">I am yellow. Monkeys like me. What am I?</div>"""),
        ("Numbers 11–20", """<table><tr><td>11 eleven</td><td>12 twelve</td><td>13 thirteen</td><td>14 fourteen</td><td>15 fifteen</td></tr>
<tr><td>16 sixteen</td><td>17 seventeen</td><td>18 eighteen</td><td>19 nineteen</td><td>20 twenty</td></tr></table>"""),
    ],
    ("ingliz", 3): [
        ("Days of the week – Hafta kunlari", """<table><tr><td>Monday – dushanba</td><td>Tuesday – seshanba</td></tr><tr><td>Wednesday – chorshanba</td><td>Thursday – payshanba</td></tr>
<tr><td>Friday – juma</td><td>Saturday – shanba</td></tr><tr><td colspan="2">Sunday – yakshanba</td></tr></table>"""),
        ("My body – Tana a'zolari", """<div class="ikki"><ul><li>eye – ko'z</li><li>ear – quloq</li><li>nose – burun</li></ul><ul><li>mouth – og'iz</li><li>hand – qo'l</li><li>leg – oyoq</li></ul></div>
<div class="misol">eye – see, ear – hear, nose – smell</div>"""),
        ("have got / has got", """<ul><li>I / We / They <b>have got</b> a dog.</li><li>He / She <b>has got</b> a doll.</li></ul>
<div class="savol">Have you got a cat? – Yes, I have. / No, I haven't.</div>"""),
        ("can / can't", """<ul><li>Birds <b>can</b> fly. – Qushlar ucha oladi.</li><li>Fish <b>can't</b> walk. – Baliqlar yura olmaydi.</li></ul>
<div class="misol">Can you swim? – Yes, I can.</div>"""),
        ("in / on / under", """<ul><li>The cat is <b>in</b> the box. – ichida</li><li>The book is <b>on</b> the table. – ustida</li><li>The ball is <b>under</b> the chair. – ostida</li></ul>"""),
        ("There is / There are", """<ul><li><b>There is</b> a pen in my bag. (bitta)</li><li><b>There are</b> two books on the table. (ko'p)</li></ul>"""),
        ("Food and drinks – Taomlar", """<div class="ikki"><ul><li>bread – non</li><li>milk – sut</li><li>tea – choy</li></ul><ul><li>juice – sharbat</li><li>meat – go'sht</li><li>egg – tuxum</li></ul></div>
<div class="misol">I like milk. I don't like tea.</div>"""),
    ],
    ("ingliz", 4): [
        ("Present Simple", """<p>Har kuni, odatda bajariladigan ish:</p><ul><li>I <b>go</b> to school every day.</li><li>He <b>goes</b> to school. (he/she/it + <b>-s</b>)</li>
<li><b>Does</b> she like milk? – Yes, she does.</li></ul>"""),
        ("Present Continuous", """<p>Hozir, ayni paytda bo'layotgan ish: <b>am/is/are + -ing</b></p>
<ul><li>I <b>am reading</b> a book now.</li><li>They <b>are playing</b> football.</li></ul>"""),
        ("Comparatives – Taqqoslash", """<table><tr><td>big</td><td>bigger</td><td>the biggest</td></tr><tr><td>tall</td><td>taller</td><td>the tallest</td></tr>
<tr><td>fast</td><td>faster</td><td>the fastest</td></tr></table>
<div class="misol">An elephant is bigger than a dog.</div>"""),
        ("Question words", """<ul><li><b>Where</b> – qayerda? Where do you live?</li><li><b>When</b> – qachon? When is your birthday?</li>
<li><b>Who</b> – kim? &nbsp; <b>What</b> – nima?</li></ul>"""),
        ("Telling the time – Soat", """<ul><li>7:00 – seven o'clock</li><li>7:15 – quarter past seven</li><li>7:30 – half past seven</li><li>7:45 – quarter to eight</li></ul>"""),
        ("Months and seasons", """<ul><li>Winter: December, January, February</li><li>Spring: March, April, May</li><li>Summer: June, July, August</li><li>Autumn: September, October, November</li></ul>"""),
        ("Jobs and places", """<div class="ikki"><ul><li>teacher – o'qituvchi</li><li>doctor – shifokor</li><li>driver – haydovchi</li></ul>
<ul><li>school – maktab</li><li>hospital – kasalxona</li><li>library – kutubxona</li></ul></div>"""),
    ],

    # ======================== TABIIY FAN ========================
    ("tabiiy", 1): [
        ("Yil fasllari", """<div class="ikki"><ul><li>❄️ <b>Qish</b> – qor, sovuq</li><li>🌸 <b>Bahor</b> – gullar ochiladi</li></ul>
<ul><li>☀️ <b>Yoz</b> – issiq, mevalar pishadi</li><li>🍂 <b>Kuz</b> – barglar to'kiladi</li></ul></div>
<div class="savol">Hozir qaysi fasl?</div>"""),
        ("Tirik va jonsiz tabiat", """<div class="ikki"><div><b>Tirik:</b><br>odam, hayvon, o'simlik – o'sadi, oziqlanadi, nafas oladi</div><div><b>Jonsiz:</b><br>tosh, suv, havo, Quyosh</div></div>"""),
        ("Sezgi a'zolari", """<ul><li>👀 ko'z – ko'ramiz</li><li>👂 quloq – eshitamiz</li><li>👃 burun – hidlaymiz</li><li>👅 til – ta'mni bilamiz</li><li>✋ teri – sezamiz</li></ul>"""),
        ("O'simlik qismlari", """<p class="katta">ildiz → poya → barg → gul → meva</p>
<ul><li>Ildiz tuproqdan suv oladi.</li><li>Gul o'rnida meva paydo bo'ladi.</li></ul>"""),
        ("Uy va yovvoyi hayvonlar", """<div class="ikki"><div><b>Uy hayvonlari:</b><br>sigir, qo'y, echki, mushuk, it</div><div><b>Yovvoyi hayvonlar:</b><br>bo'ri, tulki, ayiq, quyon</div></div>
<div class="misol">Qo'yning bolasi – qo'zichoq, sigirning bolasi – buzoq.</div>"""),
        ("Sog'lom bo'lamiz", """<ul><li>🧼 Ovqatdan oldin qo'lni sovunlab yuvamiz.</li><li>🪥 Tishni kuniga 2 marta yuvamiz.</li><li>🏃 Ertalab badantarbiya qilamiz.</li><li>🧥 Qishda issiq kiyinamiz.</li></ul>"""),
    ],
    ("tabiiy", 2): [
        ("Ob-havo va termometr", """<ul><li>Havo haroratini <b>termometr</b> o'lchaydi.</li><li>Shamol yo'nalishini <b>flyuger</b> ko'rsatadi.</li></ul>
<div class="misol">+25 °C – issiq, 0 °C – suv muzlaydi, −10 °C – sovuq.</div>"""),
        ("Suvning holatlari", """<p class="katta">muz ⇄ suv ⇄ bug'</p><ul><li>Suv muzlasa – <b>muz</b> (qattiq).</li><li>Suv qizdirilsa – <b>bug'</b> (gaz).</li></ul>"""),
        ("O'simlik nimaga muhtoj?", """<p class="katta">☀️ yorug'lik + 💧 suv + 🌬 havo + 🌱 tuproq</p>
<div class="misol">Qorong'i shkafdagi gul so'lib qoladi – unga yorug'lik yetishmaydi.</div>"""),
        ("Hayvonlar guruhlari", """<div class="ikki"><ul><li>🐦 <b>Qushlar</b> – pat bilan qoplangan</li><li>🐝 <b>Hasharotlar</b> – 6 ta oyoq</li></ul>
<ul><li>🐟 <b>Baliqlar</b> – tangacha, jabra</li><li>🐄 <b>Sutemizuvchilar</b> – bolasini sut bilan boqadi</li></ul></div>"""),
        ("Qushlar qishda", """<div class="ikki"><div><b>Uchib ketadi:</b><br>qaldirg'och, laylak, turna</div><div><b>Qishda qoladi:</b><br>chumchuq, musicha, qarg'a</div></div>
<div class="savol">Qishda qushlarga qanday yordam berish mumkin?</div>"""),
        ("Oziq zanjiri", """<p class="katta">o't → quyon → tulki</p><ul><li>Zanjir doim o'simlikdan boshlanadi.</li><li>Bitta bo'g'in yo'qolsa, butun zanjir o'zgaradi.</li></ul>"""),
        ("Tishlarimiz", """<ul><li>Tishni kuniga <b>2 marta</b> yuvamiz.</li><li>Shirinlikni kamroq yeymiz.</li><li>Meva va sabzavot tish uchun foydali.</li></ul>"""),
    ],
    ("tabiiy", 3): [
        ("Jismlarning holatlari", """<div class="ikki"><ul><li><b>Qattiq:</b> tosh, muz, temir</li><li><b>Suyuq:</b> suv, sut, sharbat</li></ul><ul><li><b>Gaz:</b> havo, bug'</li></ul></div>"""),
        ("Suvning tabiatda aylanishi", """<p class="katta">bug'lanish → bulut → yog'in → daryo</p>
<ul><li>Quyosh suvni isitadi, suv bug'lanadi.</li><li>Bug' sovib, bulut hosil qiladi.</li><li>Bulutdan yomg'ir yoki qor yog'adi.</li></ul>"""),
        ("Odam a'zolari", """<ul><li>❤️ <b>Yurak</b> – qonni butun tanaga haydaydi.</li><li>🫁 <b>O'pka</b> – nafas olamiz.</li><li>🧠 <b>Miya</b> – o'ylaymiz, boshqaramiz.</li></ul>"""),
        ("Magnit", """<ul><li>Magnit <b>temir</b> buyumlarni tortadi: mix, qisqich.</li><li>Yog'och, plastik, qog'ozni tortmaydi.</li></ul>
<div class="misol">Kompas strelkasi ham magnit – u doim shimolni ko'rsatadi.</div>"""),
        ("Kun va tun", """<p>Yer o'z o'qi atrofida <b>24 soatda</b> bir marta aylanadi.</p><ul><li>Quyoshga qaragan tomonda – kun.</li><li>Teskari tomonda – tun.</li></ul>"""),
        ("Ufq tomonlari", """<p class="katta">Shimol ⬆ &nbsp; Janub ⬇ &nbsp; Sharq ➡ &nbsp; G'arb ⬅</p><ul><li>Quyosh sharqdan chiqib, g'arbga botadi.</li><li>Ufq tomonlari kompas bilan aniqlanadi.</li></ul>"""),
        ("To'g'ri ovqatlanish", """<ul><li>🥦 Meva va sabzavot – vitaminlar</li><li>🥚 Go'sht, tuxum, loviya – oqsil (o'sish uchun)</li><li>🍬 Shirinlik va gazli suvni kamaytiramiz</li></ul>"""),
    ],
    ("tabiiy", 4): [
        ("Quyosh sistemasi", """<p>Quyosh atrofida <b>8 ta</b> sayyora aylanadi:</p>
<p class="katta">Merkuriy, Venera, Yer, Mars, Yupiter, Saturn, Uran, Neptun</p>
<div class="misol">Eng kattasi – Yupiter, Quyoshga eng yaqini – Merkuriy.</div>"""),
        ("Yer va fasllar", """<ul><li>Yer Quyosh atrofini <b>365 kunda</b> aylanib chiqadi – bu 1 yil.</li><li>Yer o'qi qiya bo'lgani uchun fasllar almashadi.</li>
<li>Oy – Yerning tabiiy yo'ldoshi.</li></ul>"""),
        ("Yer yuzasi", """<ul><li>Yer yuzasining katta qismini <b>suv</b> egallaydi.</li><li>Eng katta okean – <b>Tinch okeani</b>.</li><li>Globus – Yerning kichraytirilgan modeli.</li></ul>"""),
        ("O'zbekiston tabiati", """<ul><li>Daryolar: <b>Amudaryo</b>, <b>Sirdaryo</b></li><li>Cho'l: <b>Qizilqum</b></li><li>Tog'lar: Tyan-Shan, Pomir-Oloy tizmalari</li></ul>"""),
        ("Foydali qazilmalar", """<p>Yer ostidan olinadigan boyliklar:</p><p class="katta">ko'mir, neft, gaz, oltin, mis</p>
<div class="misol">Shamol va Quyosh – qayta tiklanadigan energiya manbalari.</div>"""),
        ("Hazm qilish tizimi", """<p class="katta">og'iz → qizilo'ngach → oshqozon → ichak</p><ul><li>Ovqatni yaxshilab chaynash kerak.</li><li>Buyrak qonni tozalaydi.</li></ul>"""),
        ("Tabiatni asraymiz", """<ul><li>«<b>Qizil kitob</b>»ga yo'qolib ketish xavfidagi o'simlik va hayvonlar kiritiladi.</li><li>Masalan: qor qoploni (irbis).</li>
<li>Daraxt ekamiz, suvni tejaymiz, chiqindini tashlamaymiz.</li></ul>"""),
    ],

    # ======================== INFORMATIKA ========================
    ("informatika", 1): [
        ("Kompyuter nima?", """<p>Kompyuter – yozish, rasm chizish, hisoblash, o'qish va o'ynash uchun yordamchi qurilma.</p>
<div class="misol">Kompyuter, planshet, telefon – raqamli qurilmalar.</div>"""),
        ("Kompyuter qismlari", """<div class="ikki"><ul><li>🖥 <b>Monitor</b> – ekran</li><li>⌨️ <b>Klaviatura</b> – yozish uchun</li></ul>
<ul><li>🖱 <b>Sichqoncha</b> – tanlash uchun</li><li>🔊 <b>Karnay</b> – ovoz</li><li>🖨 <b>Printer</b> – chop etish</li></ul></div>"""),
        ("Sichqoncha", """<ul><li>Sichqonchani stol ustida suramiz – ekranda <b>kursor</b> yuradi.</li><li>Tugmani bir bosish – <b>chertish (klik)</b>.</li><li>Tez ikki marta bosish – ochish.</li></ul>"""),
        ("Klaviatura", """<ul><li>Harf va raqam tugmalari</li><li><b>Probel</b> – eng uzun tugma, bo'sh joy qoldiradi</li><li><b>Enter</b> – yangi qatorga o'tadi</li></ul>"""),
        ("Xavfsizlik qoidalari", """<ul><li>Ekran ko'zdan <b>bir qo'l uzunligida</b> bo'lsin.</li><li>Har 15–20 daqiqada ko'zga dam bering.</li><li>Ho'l qo'l bilan kompyuterga tegmang.</li></ul>"""),
        ("Ketma-ketlik", """<p>Har bir ishning <b>tartibi</b> bor:</p><p class="katta">uyg'onamiz → yuvinamiz → nonushta</p>
<div class="savol">Tish yuvish tartibini ayting.</div>"""),
    ],
    ("informatika", 2): [
        ("Axborot", """<p>Axborotni sezgi a'zolari orqali olamiz:</p><ul><li>👀 ko'rib – matn, rasm</li><li>👂 eshitib – ovoz, musiqa</li></ul>
<div class="misol">Radio – eshitib, kitob – ko'rib olinadigan axborot.</div>"""),
        ("Kiritish va chiqarish qurilmalari", """<div class="ikki"><div><b>Kiritish:</b><br>klaviatura, sichqoncha, mikrofon, kamera</div><div><b>Chiqarish:</b><br>monitor, printer, karnay</div></div>"""),
        ("Muhim tugmalar", """<table><tr><th>Shift</th><td>bosh harf</td></tr><tr><th>Probel</th><td>bo'sh joy</td></tr>
<tr><th>Enter</th><td>yangi qator</td></tr><tr><th>Backspace</th><td>orqadagi harfni o'chirish</td></tr></table>"""),
        ("Algoritm", """<p><b>Algoritm</b> – ishni bajarish uchun aniq, ketma-ket buyruqlar.</p>
<ol><li>Choynakka suv quy.</li><li>Suvni qaynat.</li><li>Choy damla.</li></ol>"""),
        ("Robotga buyruq beramiz", """<ul><li>«2 qadam oldinga» → robot 2 qadam yuradi</li><li>«1 qadam orqaga» → 1 qadam qaytadi</li></ul>
<div class="savol">«3 qadam oldinga, 1 qadam orqaga» – robot qayerda?</div>"""),
        ("Parol va xavfsiz internet", """<ul><li>🔐 Parolni faqat siz va ota-onangiz bilsin.</li><li>🙅 Notanish odamga ism, manzil, rasm yubormang.</li><li>👨‍👩‍👧 Shubhali narsa ko'rsangiz – kattalarga ayting.</li></ul>"""),
    ],
    ("informatika", 3): [
        ("Fayl va papka", """<ul><li><b>Fayl</b> – kompyuterdagi hujjat, rasm yoki musiqa.</li><li><b>Papka</b> – fayllarni saqlaydigan «jild».</li></ul>
<div class="misol">«Rasmlar» papkasida 3 ta rasm fayli bor.</div>"""),
        ("Dasturlar", """<ul><li><b>Word</b> – matn yozish</li><li><b>Paint</b> – rasm chizish</li><li><b>Brauzer</b> – internet sahifalari</li><li><b>Kalkulyator</b> – hisoblash</li></ul>"""),
        ("Nusxalash", """<table><tr><th>Ctrl + C</th><td>nusxa olish</td></tr><tr><th>Ctrl + V</th><td>joylash</td></tr>
<tr><th>Ctrl + X</th><td>qirqib olish</td></tr><tr><th>Ctrl + Z</th><td>bekor qilish</td></tr></table>"""),
        ("Kodlash", """<p>Axborotni belgilar bilan yozish – <b>kodlash</b>.</p><p class="katta">yoqilgan 💡 = 1 &nbsp; o'chgan ⚫ = 0</p>
<div class="misol">💡⚫💡 → 101</div>"""),
        ("Takrorlash (sikl)", """<p>Bir xil buyruqni ko'p marta bajarish – <b>sikl</b>.</p>
<p class="katta">4 marta: «2 qadam yur, o'ngga buril»</p><p>Natija – robot <b>kvadrat</b> chizadi.</p>"""),
        ("Internet va elektron pochta", """<ul><li>Internet sahifalari brauzerda ochiladi.</li><li>Elektron pochta manzilida <b>@</b> belgisi bo'ladi: ali@mail.uz</li></ul>"""),
        ("Viruslar va xavfsizlik", """<ul><li><b>Virus</b> – kompyuterga zarar yetkazadigan dastur.</li><li>Notanish fayllarni ochmang.</li><li>Ishonchli parol: harf + raqam + belgi (Lola2015#qush).</li></ul>"""),
    ],
    ("informatika", 4): [
        ("Bit va bayt", """<table><tr><th>1 bayt</th><td>8 bit</td></tr><tr><th>1 KB</th><td>1 024 bayt</td></tr><tr><th>1 MB</th><td>1 024 KB</td></tr></table>
<p>Bit – axborotning eng kichik o'lchovi (0 yoki 1).</p>"""),
        ("Fayl turlari", """<ul><li><b>.jpg, .png</b> – rasm</li><li><b>.mp3</b> – musiqa</li><li><b>.mp4</b> – video</li><li><b>.docx</b> – Word hujjati</li></ul>"""),
        ("Matn muharriri", """<table><tr><th>Ctrl + A</th><td>hammasini belgilash</td></tr><tr><th>Ctrl + B</th><td>qalin</td></tr>
<tr><th>Ctrl + S</th><td>saqlash</td></tr><tr><th>Ctrl + P</th><td>chop etish</td></tr></table>"""),
        ("Ikkilik sanoq sistemasi", """<p>Kompyuter faqat <b>0</b> va <b>1</b> bilan ishlaydi.</p>
<table><tr><th>Ikkilik</th><td>1</td><td>10</td><td>11</td><td>100</td><td>101</td></tr><tr><th>O'nlik</th><td>1</td><td>2</td><td>3</td><td>4</td><td>5</td></tr></table>"""),
        ("Shartli buyruq", """<p class="katta">Agar … bo'lsa, … aks holda …</p>
<div class="misol">Agar son juft bo'lsa «Ha», aks holda «Yo'q»: 8 → Ha, 7 → Yo'q</div>"""),
        ("Sikl", """<p>«x = 1. 3 marta takrorla: x ni 2 ga ko'paytir»</p><p class="katta">1 → 2 → 4 → 8</p>"""),
        ("Internetda xavfsizlik", """<ul><li>Ma'lumotni qidiruv tizimida (Google) izlang.</li><li>Notanish odam bilan uchrashuvga bormang, ota-onangizga ayting.</li>
<li>Shaxsiy ma'lumot va parolni hech kimga bermang.</li></ul>"""),
    ],
}


def slayd_html(fan, sinf):
    """Bitta to'plamning HTML matni (Material.matn uchun)."""
    nom, belgi = FAN_NOMI[fan]
    qismlar = [f'<section class="slayd muqova"><div class="belgi-katta">{belgi}</div><h1>{nom}</h1>'
               f'<p>{sinf}-sinf · 1-yarim yillik mavzular</p><small>Yosh bilimdonlar MEGM</small></section>']
    for sarlavha, matn in SLAYDLAR[fan, sinf]:
        qismlar.append(f'<section class="slayd"><h2>{sarlavha}</h2>{matn}</section>')
    return "\n".join(qismlar)
