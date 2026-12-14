"""Story reels v2 (14 Dec 2026): each story told as a short narrated story over stock footage.

Same 32 stories, same ids and order as stories.py (so the posting schedule does not change).
Each story has:
  cover  : 2 short lines shown big in the first seconds (the hook on screen)
  beats  : the narration, one beat per line: "scene | Roman Urdu (captions) | Urdu (read by the voice)"
           scene is a tag from assets/clips.txt (desert, mosque, night, storm, fire, rain, light, sea,
           dark, quran, prayer, makkah, garden, water, city, time, lamp, money, road)
  post   : the post caption opening (a question or teaser, NOT the same text as the video)
Rules: only what the sahih hadith / Qur'an ayah says. No invented details, names or numbers.

Checked 14 Dec 2026, three ways, against every source cited in stories.py: (1) Arabic, English and Urdu
text from fawazahmed0 hadith-api (Bukhari, Tirmidhi; its Muslim numbering differs, so Muslim was read
from sunnah.com), (2) sunnah.com text and reference number, (3) grades: Tirmidhi 2485 sahih; 2891 hasan;
1956 and 2910 sahih (Albani, Shakir) / hasan (Darussalam). Qur'an 39:53 from quran-api (Arabic, English,
Urdu). Extra source used in kahf-10: Bukhari 3337 (every prophet warned his people of the Dajjal).
Fixed while checking: ayatul-kursi story is about the sadaqat al-fitr of Ramadan (not zakat money);
khwab-4 follows Bukhari 1386 / 7047 wording (cheek torn to the back of the head, Qur'an left and
obligatory prayer slept through).
The first beat is the hook: it must make people stop scrolling. The last beat asks for a comment or share.
"""

RAW = {
'arsh-7': dict(cover=['US DIN SIRF', 'EK SAAYA HOGA'], post='Qayamat ke din jab koi saaya nahi hoga, 7 log aise honge jin par Arsh ka saaya hoga. Kya aap un mein ho?', beats='''
desert | Ek din aisa aayega jab kahin koi saaya nahi hoga. | ایک دن ایسا آئے گا جب کہیں کوئی سایہ نہیں ہوگا۔
storm | Siwaye ek saaye ke. Allah ke Arsh ka saaya. | سوائے ایک سائے کے۔ اللہ کے عرش کا سایہ۔
light | Aur Nabi ﷺ ne bataya, ye saaya sirf saat logon ko milega. | اور نبی صلی اللہ علیہ وسلم نے بتایا، یہ سایہ سات لوگوں کو ملے گا۔
city | Pehla, woh hakim jo insaaf kare. Doosra, woh jawan jo Allah ki ibadat mein bara hua. | پہلا، انصاف کرنے والا حاکم۔ دوسرا، وہ جوان جو اللہ کی عبادت میں پلا بڑھا۔
mosque | Teesra, woh shakhs jis ka dil masjid mein atka rehta hai. | تیسرا، وہ شخص جس کا دل مسجد میں اٹکا رہتا ہے۔
light | Chautha, do log jo sirf Allah ke liye mohabbat karen, isi par milen, isi par juda hon. | چوتھا، دو لوگ جو صرف اللہ کے لیے محبت کریں، اسی پر ملیں اور اسی پر جدا ہوں۔
dark | Paanchva, woh jise gunah ki daawat di gayi, aur us ne kaha: main Allah se darta hoon. | پانچواں، وہ جسے گناہ کی دعوت دی گئی، اور اس نے کہا: میں اللہ سے ڈرتا ہوں۔
money | Chhatta, woh jo aise chhupa kar sadqa de ke baayen haath ko khabar na ho, daayen ne kya diya. | چھٹا، وہ جو ایسے چھپا کر صدقہ دے کہ بائیں ہاتھ کو خبر نہ ہو کہ دائیں نے کیا دیا۔
lamp | Aur saatvan, woh jo tanhai mein Allah ko yaad kare, aur us ki aankhen beh paren. | اور ساتواں، وہ جو تنہائی میں اللہ کو یاد کرے، اور اس کی آنکھیں بہہ پڑیں۔
night | Socho, in saat mein se aap ki jagah kaunsi hai? Comment mein likho. | سوچیں، ان سات میں سے آپ کی جگہ کون سی ہے؟ کمنٹ میں لکھیں۔
'''),
'khwab-4': dict(cover=['EK KHWAAB', '4 AZAAB'], post='Nabi ﷺ ne ek khwaab mein 4 tarah ke log azaab mein dekhe. In mein se ek gunah aaj bohat aam hai.', beats='''
night | Ek subah Fajr ke baad, Nabi ﷺ ne sahaba ko apna ek khwaab sunaya. | ایک صبح فجر کے بعد، نبی صلی اللہ علیہ وسلم نے صحابہ کو اپنا ایک خواب سنایا۔
dark | Aur nabi ka khwaab sach hota hai. | اور نبی کا خواب سچا ہوتا ہے۔
storm | Aap ﷺ ne dekha, ek aadmi ka sar pathar se kuchla ja raha hai. Sar phir theek hota, aur phir kuchla jata. | آپ نے دیکھا، ایک آدمی کا سر پتھر سے کچلا جا رہا ہے۔ سر پھر ٹھیک ہوتا، اور پھر کچلا جاتا۔
quran | Ye woh tha jis ne Qur'an seekha, phir chhor diya, aur farz namaz chhor kar sota raha. | یہ وہ تھا جس نے قرآن سیکھا، پھر چھوڑ دیا، اور فرض نماز چھوڑ کر سوتا رہا۔
dark | Phir ek aadmi dekha jis ki baachh gaddi tak cheeri ja rahi thi. Ye woh jhoota tha jis ka jhoot duniya mein phail jata. | پھر ایک آدمی دیکھا جس کی باچھ گدی تک چیری جا رہی تھی۔ یہ وہ جھوٹا تھا جس کا جھوٹ دنیا میں پھیل جاتا۔
fire | Phir tanoor jaisa ek garha dekha, neeche aag, aur andar nange mard aur aurtein. Ye zina karne wale the. | پھر تنور جیسا ایک گڑھا دیکھا، نیچے آگ، اور اندر ننگے مرد اور عورتیں۔ یہ زنا کرنے والے تھے۔
fire | Phir khoon ki ek nehar, us mein ek aadmi, aur us ke munh mein pathar maare ja rahe the. Ye sood khane wala tha. | پھر خون کی ایک نہر، اس میں ایک آدمی، اور اس کے منہ میں پتھر مارے جا رہے تھے۔ یہ سود کھانے والا تھا۔
light | Lekin abhi saans chal rahi hai. Aur tauba ka darwaza khula hai. | لیکن ابھی سانس چل رہی ہے۔ اور توبہ کا دروازہ کھلا ہے۔
night | Aaj raat sone se pehle tauba kar lo. Aur ye kisi apne ko bhejo. | آج رات سونے سے پہلے توبہ کر لیں۔ اور یہ کسی اپنے کو بھیجیں۔
'''),
'sayyid-istighfar': dict(cover=['SUBAH YE DUA PARHI', 'SHAAM SE PEHLE MAUT'], post='Ek dua aisi hai ke subah yaqeen se parho aur shaam se pehle maut aa jaye, to jannat ki khushkhabri hai. Kya aap ko yaad hai?', beats='''
light | Aap ne subah ek dua parhi. Aur shaam hone se pehle aap ki maut aa gayi. | آپ نے صبح ایک دعا پڑھی، اور شام ہونے سے پہلے آپ کی موت آ گئی۔
dark | Ab kya hoga? | اب کیا ہوگا؟
night | Nabi ﷺ ne ek dua ko sab se behtareen istighfar kaha. Sayyid ul Istighfar. | نبی صلی اللہ علیہ وسلم نے ایک دعا کو سب سے بہترین استغفار کہا۔ سید الاستغفار۔
quran | Is mein banda iqrar karta hai: Aye Allah, tu mera Rab hai, tu ne mujhe paida kiya, aur main tera banda hoon. | اس میں بندہ اقرار کرتا ہے: اے اللہ، تو میرا رب ہے، تو نے مجھے پیدا کیا، اور میں تیرا بندہ ہوں۔
lamp | Main tere ehsaan maanta hoon, apne gunah maanta hoon. Mujhe maaf kar de, tere siwa koi maaf nahi karta. | میں تیرے احسان مانتا ہوں، اپنے گناہ مانتا ہوں۔ مجھے معاف کر دے، تیرے سوا کوئی معاف نہیں کرتا۔
light | Aap ﷺ ne farmaya: jo din mein yaqeen ke saath parhe, aur shaam se pehle mar jaye, woh jannati hai. | آپ نے فرمایا: جو دن میں یقین کے ساتھ پڑھے، اور شام سے پہلے مر جائے، وہ جنتی ہے۔
night | Aur jo raat ko parhe, aur subah se pehle mar jaye, woh bhi jannati hai. | اور جو رات کو پڑھے، اور صبح سے پہلے مر جائے، وہ بھی جنتی ہے۔
garden | Poori dua Arabic aur tarjume ke saath Zikartone app mein hai. Aaj se roz parho. | پوری دعا عربی اور ترجمے کے ساتھ ذکرٹون ایپ میں ہے۔ آج سے روز پڑھیں۔
'''),
'do-kalime': dict(cover=['3 SECOND KE', 'DO KALIME'], post='Sirf do kalime. Zuban par halke, mizaan mein bhaari. Ye video dekhte hue ek baar parh lo.', beats='''
time | Sirf teen second. Aur aap ki mizaan bhaari ho sakti hai. | صرف تین سیکنڈ۔ اور آپ کا ترازو بھاری ہو سکتا ہے۔
light | Nabi ﷺ ne farmaya: do kalime aise hain jo zuban par bohat halke hain. | نبی صلی اللہ علیہ وسلم نے فرمایا: دو کلمے ایسے ہیں جو زبان پر بہت ہلکے ہیں۔
storm | Lekin mizaan mein bohat bhaari. | لیکن میزان میں بہت بھاری۔
garden | Aur Rahman ko bohat pasand. | اور رحمٰن کو بہت پسند۔
quran | Pehla: SubhanAllahi wa bihamdihi. | پہلا: سبحان اللہ وبحمدہ۔
quran | Doosra: SubhanAllahil Azeem. | دوسرا: سبحان اللہ العظیم۔
road | Gaari mein, kaam karte hue, lait kar, kahin bhi parh sakte ho. | گاڑی میں، کام کرتے ہوئے، لیٹ کر، کہیں بھی پڑھ سکتے ہیں۔
night | Abhi ek baar parh lo, aur comment mein likh do. | ابھی ایک بار پڑھ لیں، اور کمنٹ میں لکھ دیں۔
'''),
'3-amal-baad': dict(cover=['MAUT KE BAAD', 'SIRF 3 CHEEZEN'], post='Maut ke baad sab amal ruk jaate hain, siwaye 3 cheezon ke. Aap ne in mein se kya shuru kiya?', beats='''
dark | Jis din aap ki saans rukegi, us din aap ke amal bhi ruk jayenge. | جس دن آپ کی سانس رکے گی، اس دن آپ کے عمل بھی رک جائیں گے۔
time | Namaz, roza, zikr, sab khatam. | نماز، روزہ، ذکر، سب ختم۔
light | Lekin Nabi ﷺ ne farmaya: teen cheezen aisi hain jin ka sawab chalta rehta hai. | لیکن نبی صلی اللہ علیہ وسلم نے فرمایا: تین چیزیں ایسی ہیں جن کا ثواب چلتا رہتا ہے۔
water | Pehli: sadqa e jariya. Jaise paani, masjid, ya koi bhalai jo log istemal karte rahen. | پہلی: صدقہ جاریہ۔ جیسے پانی، مسجد، یا کوئی بھلائی جو لوگ استعمال کرتے رہیں۔
quran | Doosri: woh ilm jis se log faida uthate rahen. | دوسری: وہ علم جس سے لوگ فائدہ اٹھاتے رہیں۔
lamp | Teesri: nek aulaad, jo aap ke liye dua kare. | تیسری: نیک اولاد، جو آپ کے لیے دعا کرے۔
mosque | To aaj se apne liye ek aisa amal shuru karo, jo aap ke baad bhi chalta rahe. | تو آج سے اپنے لیے ایک ایسا عمل شروع کریں، جو آپ کے بعد بھی چلتا رہے۔
night | Aur ye video share karna bhi, kisi ke liye ilm ban sakta hai. | اور یہ ویڈیو شیئر کرنا بھی، کسی کے لیے علم بن سکتا ہے۔
'''),
'namaz-chhorna': dict(cover=['NAMAZ CHHOR DI?', 'RUKO, YE SUNO'], post='Nabi ﷺ ne namaz chhorne ko kufr aur shirk ki hadd se mila diya. Agli namaz se shuru karein?', beats='''
storm | Aap ne aaj kitni namazen chhori? | آپ نے آج کتنی نمازیں چھوڑیں؟
dark | Ruko. Ye ek hadith suno. | رکیں۔ یہ ایک حدیث سنیں۔
mosque | Nabi ﷺ ne farmaya: aadmi aur shirk o kufr ke darmiyan, namaz ka chhor dena hai. | نبی صلی اللہ علیہ وسلم نے فرمایا: آدمی اور شرک و کفر کے درمیان، نماز کا چھوڑ دینا ہے۔
fire | Socho, namaz hi woh deewar hai jo hamein us taraf jaane se rokti hai. | سوچیں، نماز ہی وہ دیوار ہے جو ہمیں اس طرف جانے سے روکتی ہے۔
time | Jo namaz qaza ho gayi, use foran parho. Chhor kar mat baitho. | جو نماز قضا ہو گئی، اسے فوراً پڑھیں۔ چھوڑ کر مت بیٹھیں۔
prayer | Aur Allah se istiqamat maango. | اور اللہ سے استقامت مانگیں۔
mosque | Poori zindagi ka plan nahi. Bas agli namaz. | پوری زندگی کا منصوبہ نہیں۔ بس اگلی نماز۔
light | Agli namaz ka waqt kab hai? Comment mein likho, aur parh kar aao. | اگلی نماز کا وقت کب ہے؟ کمنٹ میں لکھیں، اور پڑھ کر آئیں۔
'''),
'ayatul-kursi-sone': dict(cover=['3 RAAT CHOR AAYA', 'AUR EK AYAT SIKHA GAYA'], post='Abu Hurairah ke paas 3 raat ek chor aaya, aur jaate jaate sone se pehle ki ek ayat sikha gaya. Woh chor kaun tha?', beats='''
night | Nabi ﷺ ne Abu Hurairah ko Ramzan ke sadqa e fitr ki hifazat par lagaya. | نبی صلی اللہ علیہ وسلم نے ابو ہریرہ کو رمضان کے صدقہ فطر کی حفاظت پر لگایا۔
dark | Raat ko ek aane wala aaya, aur khaana uthane laga. Unhon ne use pakar liya. | رات کو ایک آنے والا آیا، اور کھانا اٹھانے لگا۔ انہوں نے اسے پکڑ لیا۔
lamp | Us ne majboori bataai, to unhon ne chhor diya. Doosri raat phir aaya. Teesri raat phir. | اس نے مجبوری بتائی، تو انہوں نے چھوڑ دیا۔ دوسری رات پھر آیا۔ تیسری رات پھر۔
storm | Teesri raat us ne kaha: mujhe chhor do, main tumhein aise kalimaat sikhata hoon jin se Allah faida dega. | تیسری رات اس نے کہا: مجھے چھوڑ دو، میں تمہیں ایسے کلمات سکھاتا ہوں جن سے اللہ فائدہ دے گا۔
quran | Jab bistar par jao, Ayatul Kursi parho. Subah tak Allah ki taraf se ek muhafiz rahega, aur shaitan qareeb nahi aayega. | جب بستر پر جاؤ، آیت الکرسی پڑھو۔ صبح تک اللہ کی طرف سے ایک محافظ رہے گا، اور شیطان قریب نہیں آئے گا۔
mosque | Subah Nabi ﷺ ne farmaya: us ne sach kaha, halaanke woh bara jhoota hai. | صبح نبی صلی اللہ علیہ وسلم نے فرمایا: اس نے سچ کہا، حالانکہ وہ بڑا جھوٹا ہے۔
dark | Jaante ho woh kaun tha? Woh shaitan tha. | جانتے ہو وہ کون تھا؟ وہ شیطان تھا۔
night | Aaj raat sone se pehle Ayatul Kursi parhna mat bhoolna. Kisi apne ko bhi yaad dilao. | آج رات سونے سے پہلے آیت الکرسی پڑھنا مت بھولیں۔ کسی اپنے کو بھی یاد دلائیں۔
'''),
'thoda-hamesha': dict(cover=['ALLAH KO SAB SE PASAND', 'KAUNSA AMAL?'], post='Allah ko sab se pasand amal bara nahi, kuch aur hai. Aap roz kaunsa chhota amal karte ho?', beats='''
light | Allah ko sab se zyada pasand amal kaunsa hai? | اللہ کو سب سے زیادہ پسند عمل کون سا ہے؟
dark | Jawab shayad aap ko hairan kar de. | جواب شاید آپ کو حیران کر دے۔
mosque | Nabi ﷺ ne farmaya: Allah ko sab se pasand woh amal hai jo hamesha kiya jaye, chahe thoda ho. | نبی صلی اللہ علیہ وسلم نے فرمایا: اللہ کو سب سے پسند وہ عمل ہے جو ہمیشہ کیا جائے، چاہے تھوڑا ہو۔
water | Paani ka qatra roz girta rahe, to pathar mein bhi raasta bana deta hai. | پانی کا قطرہ روز گرتا رہے، تو پتھر میں بھی راستہ بنا دیتا ہے۔
quran | Roz ek page Qur'an. | روز ایک صفحہ قرآن۔
prayer | Roz thoda sa zikr. | روز تھوڑا سا ذکر۔
night | Raat ko do rakat. | رات کو دو رکعت۔
road | Bara plan nahi. Chhota amal, magar roz. Aap kaunsa shuru karoge? Comment karo. | بڑا منصوبہ نہیں۔ چھوٹا عمل، مگر روز۔ آپ کون سا شروع کریں گے؟ کمنٹ کریں۔
'''),
'maa-3-baar': dict(cover=['EK SAWAL', 'TEEN BAAR EK JAWAB'], post='Ek sahabi ne poocha sab se zyada haq kis ka hai. Nabi ﷺ ne ek hi jawab teen baar diya.', beats='''
desert | Ek shakhs Nabi ﷺ ke paas aaya, aur ek sawal poocha. | ایک شخص نبی صلی اللہ علیہ وسلم کے پاس آیا، اور ایک سوال پوچھا۔
mosque | Mere achhe sulook ka sab se zyada haqdaar kaun hai? | میرے اچھے سلوک کا سب سے زیادہ حقدار کون ہے؟
light | Aap ﷺ ne farmaya: teri maa. | آپ نے فرمایا: تیری ماں۔
light | Us ne poocha: phir kaun? Farmaya: teri maa. | اس نے پوچھا: پھر کون؟ فرمایا: تیری ماں۔
light | Phir kaun? Farmaya: teri maa. | پھر کون؟ فرمایا: تیری ماں۔
garden | Phir kaun? Farmaya: tera baap. | پھر کون؟ فرمایا: تیرا باپ۔
lamp | Teen baar maa. Kyunke us ki qurbaniyan hum gin bhi nahi sakte. | تین بار ماں۔ کیونکہ اس کی قربانیاں ہم گن بھی نہیں سکتے۔
night | Aaj maa ko phone karo, ya un ka haath choom lo. Aur ye video unhein bhejo. | آج ماں کو فون کریں، یا ان کا ہاتھ چوم لیں۔ اور یہ ویڈیو انہیں بھیجیں۔
'''),
'ghussa': dict(cover=['ASLI PEHLWAN', 'KAUN HAI?'], post='Asli pehlwan woh nahi jo sab ko gira de. Nabi ﷺ ne kise taqatwar kaha?', beats='''
storm | Asli pehlwan kaun hai? | اصل پہلوان کون ہے؟
dark | Woh nahi jo aap samajh rahe ho. | وہ نہیں جو آپ سمجھ رہے ہیں۔
mosque | Nabi ﷺ ne farmaya: taqatwar woh nahi jo logon ko pachhaar de. | نبی صلی اللہ علیہ وسلم نے فرمایا: طاقتور وہ نہیں جو لوگوں کو پچھاڑ دے۔
light | Taqatwar woh hai jo ghusse ke waqt khud ko qaboo mein rakhe. | طاقتور وہ ہے جو غصے کے وقت خود کو قابو میں رکھے۔
desert | Ek shakhs aaya aur kaha: mujhe nasihat kijiye. Aap ﷺ ne farmaya: ghussa na karo. | ایک شخص آیا اور کہا: مجھے نصیحت کیجیے۔ آپ نے فرمایا: غصہ نہ کرو۔
sea | Us ne baar baar poocha. Aur har baar yahi jawab mila: ghussa na karo. | اس نے بار بار پوچھا۔ اور ہر بار یہی جواب ملا: غصہ نہ کرو۔
water | Agli dafa ghussa aaye, to chup ho jao. Baat baad mein karna. | اگلی دفعہ غصہ آئے، تو چپ ہو جائیں۔ بات بعد میں کریں۔
night | Ye us dost ko bhejo jise ghussa jaldi aata hai. | یہ اس دوست کو بھیجیں جسے غصہ جلدی آتا ہے۔
'''),
'jannat-khazana': dict(cover=['JANNAT KA', 'EK KHAZANA'], post='Jannat ke khazanon mein se ek khazana, jo aap ki zuban par aa sakta hai. Kya aap jaante ho kaunsa?', beats='''
desert | Ek safar mein sahaba buland aawaz se Allahu Akbar keh rahe the. | ایک سفر میں صحابہ بلند آواز سے اللہ اکبر کہہ رہے تھے۔
mosque | Nabi ﷺ ne farmaya: apne aap par narmi karo. Tum kisi behre ya ghaib ko nahi pukaar rahe. | نبی صلی اللہ علیہ وسلم نے فرمایا: اپنے آپ پر نرمی کرو۔ تم کسی بہرے یا غائب کو نہیں پکار رہے۔
light | Phir Abu Musa se farmaya: kya main tumhein jannat ke khazanon mein se ek khazana na bataun? | پھر ابو موسیٰ سے فرمایا: کیا میں تمہیں جنت کے خزانوں میں سے ایک خزانہ نہ بتاؤں؟
garden | La hawla wa la quwwata illa billah. | لا حول ولا قوۃ الا باللہ۔
night | Matlab: na kisi cheez se bachne ki taqat hai, na kuch karne ki quwwat, magar Allah se. | مطلب: نہ کسی چیز سے بچنے کی طاقت ہے، نہ کچھ کرنے کی قوت، مگر اللہ سے۔
storm | Jab pareshani ho, jab kaam mushkil lage, ye parho. | جب پریشانی ہو، جب کام مشکل لگے، یہ پڑھیں۔
light | Ek jumla. Aur jannat ka khazana. Abhi ek baar parh lo, aur comment mein likh do. | ایک جملہ۔ اور جنت کا خزانہ۔ ابھی ایک بار پڑھ لیں، اور کمنٹ میں لکھ دیں۔
'''),
'asli-musalman': dict(cover=['ASLI MUSALMAN', 'KAUN HAI?'], post='Nabi ﷺ ne ek jumle mein bata diya ke asli musalman kaun hai. Aaj ke comments aur messages bhi is mein aate hain.', beats='''
city | Asli musalman kaun hai? | اصل مسلمان کون ہے؟
mosque | Nabi ﷺ ne ek jumle mein bata diya. | نبی صلی اللہ علیہ وسلم نے ایک جملے میں بتا دیا۔
light | Musalman woh hai jis ki zuban aur haath se doosre musalman mehfooz rahen. | مسلمان وہ ہے جس کی زبان اور ہاتھ سے دوسرے مسلمان محفوظ رہیں۔
storm | Zuban se: na gaali, na taana, na gheebat. | زبان سے: نہ گالی، نہ طعنہ، نہ غیبت۔
dark | Haath se: na maar peet, na kisi ka haq maarna. | ہاتھ سے: نہ مار پیٹ، نہ کسی کا حق مارنا۔
city | Aur aaj ki zuban, hamare comments aur messages bhi hain. | اور آج کی زبان، ہمارے کمنٹس اور میسجز بھی ہیں۔
road | Aur farmaya: muhajir woh hai jo un cheezon ko chhor de jin se Allah ne roka. | اور فرمایا: مہاجر وہ ہے جو ان چیزوں کو چھوڑ دے جن سے اللہ نے روکا۔
night | Aaj kisi ka dil na dukhao. Agar ye baat achhi lagi, to aage bhejo. | آج کسی کا دل نہ دکھائیں۔ اگر یہ بات اچھی لگی، تو آگے بھیجیں۔
'''),
'100-subhanallah': dict(cover=['SAMANDAR KI JHAAG', 'JITNE GUNAH?'], post='Gunah samandar ki jhaag jitne hon, phir bhi maaf? Sirf 2 minute ka amal.', beats='''
sea | Samandar ki jhaag dekho. Kya koi isay gin sakta hai? | سمندر کی جھاگ دیکھیں۔ کیا کوئی اسے گن سکتا ہے؟
dark | Ab socho, agar gunah itne hon. | اب سوچیں، اگر گناہ اتنے ہوں۔
light | Nabi ﷺ ne farmaya: jo din mein sau baar SubhanAllahi wa bihamdihi kahe, | نبی صلی اللہ علیہ وسلم نے فرمایا: جو دن میں سو بار سبحان اللہ وبحمدہ کہے،
sea | us ke gunah maaf kar diye jaate hain, chahe samandar ki jhaag ke barabar hon. | اس کے گناہ معاف کر دیے جاتے ہیں، چاہے سمندر کی جھاگ کے برابر ہوں۔
time | Sau baar. Sirf do se teen minute. | سو بار۔ صرف دو سے تین منٹ۔
prayer | Zikartone app ki tasbeeh se gin sakte ho. | ذکرٹون ایپ کی تسبیح سے گن سکتے ہیں۔
night | Aaj ka target: sau. Shuru karo, aur comment mein SubhanAllah likho. | آج کا ہدف: سو۔ شروع کریں، اور کمنٹ میں سبحان اللہ لکھیں۔
'''),
'rehmat-100': dict(cover=['ALLAH KI REHMAT', 'KE 100 HISSE'], post='Allah ki rehmat ke 100 hisse hain. Hamein duniya mein sirf 1 mila. Baqi 99 kahan hain?', beats='''
light | Allah ne apni rehmat ke sau hisse kiye. | اللہ نے اپنی رحمت کے سو حصے کیے۔
night | Ninnaanve apne paas rakhe. Aur sirf ek hissa zameen par bheja. | ننانوے اپنے پاس رکھے۔ اور صرف ایک حصہ زمین پر بھیجا۔
garden | Isi ek hisse se saari makhlooq ek doosre par reham karti hai. | اسی ایک حصے سے ساری مخلوق ایک دوسرے پر رحم کرتی ہے۔
desert | Yahan tak ke ghodi apna pair utha leti hai, ke us ka bacha kuchla na jaye. | یہاں تک کہ گھوڑی اپنا پاؤں اٹھا لیتی ہے، کہ اس کا بچہ کچلا نہ جائے۔
lamp | Maa ki mamta, dost ki narmi, sab isi ek hisse se hai. | ماں کی ممتا، دوست کی نرمی، سب اسی ایک حصے سے ہے۔
light | Ab socho, ninnaanve hisse kitne honge. | اب سوچیں، ننانوے حصے کتنے ہوں گے۔
night | Allah ki rehmat aap ke gunahon se bari hai. Mayoos mat ho. Ye kisi ko bhejo jise is ki zaroorat hai. | اللہ کی رحمت آپ کے گناہوں سے بڑی ہے۔ مایوس مت ہوں۔ یہ کسی کو بھیجیں جسے اس کی ضرورت ہے۔
'''),
'raat-teesra-hissa': dict(cover=['HAR RAAT EK WAQT', 'JAB ALLAH POOCHTA HAI'], post='Har raat ek waqt aata hai jab Allah khud poochta hai: hai koi maangne wala? Aap us waqt kahan hote ho?', beats='''
night | Har raat ek waqt aata hai, jab duniya so rahi hoti hai. | ہر رات ایک وقت آتا ہے، جب دنیا سو رہی ہوتی ہے۔
time | Raat ka aakhri tihai hissa. | رات کا آخری تہائی حصہ۔
light | Nabi ﷺ ne farmaya: us waqt hamara Rab qareebi aasman par aata hai, aur farmata hai: | نبی صلی اللہ علیہ وسلم نے فرمایا: اس وقت ہمارا رب قریبی آسمان پر آتا ہے، اور فرماتا ہے:
night | Hai koi jo mujh se dua kare, ke main qabool karun? | ہے کوئی جو مجھ سے دعا کرے، کہ میں قبول کروں؟
light | Hai koi jo mujh se maange, ke main use doon? | ہے کوئی جو مجھ سے مانگے، کہ میں اسے دوں؟
lamp | Hai koi jo mujh se maafi maange, ke main use maaf karun? | ہے کوئی جو مجھ سے معافی مانگے، کہ میں اسے معاف کروں؟
time | Fajr se pehle sirf das minute ka alarm laga lo. | فجر سے پہلے صرف دس منٹ کا الارم لگا لیں۔
night | Aaj raat apni dua Allah ko sunao. Aur comment mein Ameen likho. | آج رات اپنی دعا اللہ کو سنائیں۔ اور کمنٹ میں آمین لکھیں۔
'''),
'haya': dict(cover=['IMAAN KI EK SHAAKH', 'JISE LOG KAMZORI SAMJHTE HAIN'], post='Imaan ki 60 se zyada shaakhen hain. Ek shaakh ko aaj log kamzori samajhte hain.', beats='''
garden | Imaan ki saath se zyada shaakhen hain. | ایمان کی ساٹھ سے زیادہ شاخیں ہیں۔
city | Aur ek shaakh aisi hai, jise aaj log kamzori samajhte hain. | اور ایک شاخ ایسی ہے، جسے آج لوگ کمزوری سمجھتے ہیں۔
light | Nabi ﷺ ne farmaya: aur haya imaan ki ek shaakh hai. | نبی صلی اللہ علیہ وسلم نے فرمایا: اور حیا ایمان کی ایک شاخ ہے۔
dark | Nazar ki haya. | نظر کی حیا۔
city | Zuban ki haya. Phone aur screen ki haya. | زبان کی حیا۔ فون اور اسکرین کی حیا۔
lamp | Aur tanhai mein bhi, Allah se haya. | اور تنہائی میں بھی، اللہ سے حیا۔
night | Haya kamzori nahi. Haya imaan hai. Agree ho to comment karo. | حیا کمزوری نہیں۔ حیا ایمان ہے۔ متفق ہیں تو کمنٹ کریں۔
'''),
'sach': dict(cover=['EK AADAT JANNAT TAK', 'US KI ULTI AAG TAK'], post='Ek aadat insaan ko jannat tak le jati hai, aur us ki ulti aag tak. Mazaak mein bhi?', beats='''
road | Ek aadat aap ko jannat tak le ja sakti hai. | ایک عادت آپ کو جنت تک لے جا سکتی ہے۔
fire | Aur us ki ulti, aag tak. | اور اس کی الٹی، آگ تک۔
light | Nabi ﷺ ne farmaya: sach neki ki taraf le jata hai, aur neki jannat ki taraf. | نبی صلی اللہ علیہ وسلم نے فرمایا: سچ نیکی کی طرف لے جاتا ہے، اور نیکی جنت کی طرف۔
garden | Insaan sach bolta rehta hai, yahan tak ke woh siddiq ban jata hai. | انسان سچ بولتا رہتا ہے، یہاں تک کہ وہ صدیق بن جاتا ہے۔
storm | Aur jhoot gunah ki taraf le jata hai, aur gunah aag ki taraf. | اور جھوٹ گناہ کی طرف لے جاتا ہے، اور گناہ آگ کی طرف۔
dark | Aadmi jhoot bolta rehta hai, yahan tak ke Allah ke haan jhoota likh diya jata hai. | آدمی جھوٹ بولتا رہتا ہے، یہاں تک کہ اللہ کے ہاں جھوٹا لکھ دیا جاتا ہے۔
night | Aaj poora din, sirf sach. Mazaak mein bhi. Kar sakte ho? | آج پورا دن، صرف سچ۔ مذاق میں بھی۔ کر سکتے ہیں؟
'''),
'do-nematein': dict(cover=['2 NEMATEIN', 'JIN MEIN LOG GHAATA KHATE HAIN'], post='Do nematein jin mein aksar log ghaate mein hain. Aaj aap ka kitna waqt scroll mein gaya?', beats='''
time | Do nematein aisi hain, jin mein aksar log ghaata utha jaate hain. | دو نعمتیں ایسی ہیں، جن میں اکثر لوگ گھاٹا اٹھا جاتے ہیں۔
dark | Aur shayad aap bhi. | اور شاید آپ بھی۔
garden | Nabi ﷺ ne farmaya: pehli, sehat. | نبی صلی اللہ علیہ وسلم نے فرمایا: پہلی، صحت۔
time | Doosri, faraghat ka waqt. | دوسری، فراغت کا وقت۔
city | Aaj aap ne kitne ghante scroll kiye? | آج آپ نے کتنے گھنٹے اسکرول کیے؟
quran | Us waqt mein se sirf das minute Qur'an ko de do. | اس وقت میں سے صرف دس منٹ قرآن کو دے دیں۔
night | Bimari aur masroofiyat se pehle, in ki qadar kar lo. Ye kisi dost ko bhejo. | بیماری اور مصروفیت سے پہلے، ان کی قدر کر لیں۔ یہ کسی دوست کو بھیجیں۔
'''),
'musafir': dict(cover=['KANDHA PAKRA', 'AUR EK BAAT KAHI'], post='Nabi ﷺ ne Ibn Umar ka kandha pakra aur ek baat kahi jo poori zindagi badal de.', beats='''
desert | Ek din Nabi ﷺ ne Abdullah ibn Umar ka kandha pakra. | ایک دن نبی صلی اللہ علیہ وسلم نے عبد اللہ بن عمر کا کندھا پکڑا۔
road | Aur farmaya: duniya mein aise raho, jaise ajnabi ho, ya raaste ka musafir. | اور فرمایا: دنیا میں ایسے رہو، جیسے اجنبی ہو، یا راستے کا مسافر۔
night | Ibn Umar kaha karte the: shaam ho jaye to subah ka intezar na karo. | ابن عمر کہا کرتے تھے: شام ہو جائے تو صبح کا انتظار نہ کرو۔
light | Aur subah ho jaye to shaam ka intezar na karo. | اور صبح ہو جائے تو شام کا انتظار نہ کرو۔
garden | Sehat mein, bimari ke liye kuch kama lo. | صحت میں، بیماری کے لیے کچھ کما لو۔
time | Aur zindagi mein, maut ke liye. | اور زندگی میں، موت کے لیے۔
road | Musafir saaman kam rakhta hai, aur manzil yaad rakhta hai. Aap ki manzil kya hai? | مسافر سامان کم رکھتا ہے، اور منزل یاد رکھتا ہے۔ آپ کی منزل کیا ہے؟
'''),
'quran-behtareen': dict(cover=['TUM MEIN SAB SE BEHTAR', 'KAUN HAI?'], post='Tum mein sab se behtar kaun? Paisa, shohrat, degree nahi. Nabi ﷺ ne kuch aur bataya.', beats='''
city | Tum mein sab se behtar kaun hai? | تم میں سب سے بہتر کون ہے؟
money | Jis ke paas paisa zyada hai? Jis ki shohrat zyada hai? | جس کے پاس پیسہ زیادہ ہے؟ جس کی شہرت زیادہ ہے؟
mosque | Nabi ﷺ ne farmaya: tum mein sab se behtar woh hai, jo Qur'an seekhe, aur sikhaye. | نبی صلی اللہ علیہ وسلم نے فرمایا: تم میں سب سے بہتر وہ ہے، جو قرآن سیکھے، اور سکھائے۔
quran | Roz thoda seekho. Tarjume ke saath, samajh kar. | روز تھوڑا سیکھیں۔ ترجمے کے ساتھ، سمجھ کر۔
quran | Aur ghar walon ko ek ayat sikhao. | اور گھر والوں کو ایک آیت سکھائیں۔
lamp | Zikartone app mein word by word tarjuma hai. | ذکرٹون ایپ میں لفظ بہ لفظ ترجمہ ہے۔
night | Aaj ek ayat seekho, aur kisi ko sikhao. Ye video bhi aage bhejo. | آج ایک آیت سیکھیں، اور کسی کو سکھائیں۔ یہ ویڈیو بھی آگے بھیجیں۔
'''),
'padosi': dict(cover=['JIBREEL BAAR BAAR', 'IS KI TAKEED KARTE'], post='Jibreel ne ek cheez ki itni takeed ki ke Nabi ﷺ ko laga isay waaris bana diya jayega.', beats='''
light | Jibreel baar baar ek baat ki takeed karte rahe. | جبریل بار بار ایک بات کی تاکید کرتے رہے۔
night | Itni, ke Nabi ﷺ ko laga, | اتنی، کہ نبی صلی اللہ علیہ وسلم کو لگا،
storm | ke shayad use waaris bana diya jayega. | کہ شاید اسے وارث بنا دیا جائے گا۔
city | Woh kaun tha? Padosi. | وہ کون تھا؟ پڑوسی۔
lamp | Kuch pakao, to thoda padosi ko bhi bhej do. | کچھ پکائیں، تو تھوڑا پڑوسی کو بھی بھیج دیں۔
dark | Shor aur takleef se use bachao. | شور اور تکلیف سے اسے بچائیں۔
rain | Bimar ho to haal poocho. | بیمار ہو تو حال پوچھیں۔
night | Aakhri baar padosi ka haal kab poocha tha? Comment mein batao. | آخری بار پڑوسی کا حال کب پوچھا تھا؟ کمنٹ میں بتائیں۔
'''),
'muskurana': dict(cover=['EK SADQA', 'JIS MEIN PAISA NAHI LAGTA'], post='Ek sadqa jis mein ek rupaya nahi lagta. Aaj aap ne kitni dafa diya?', beats='''
money | Sadqa sirf paison se nahi hota. | صدقہ صرف پیسوں سے نہیں ہوتا۔
light | Nabi ﷺ ne farmaya: apne bhai ke saamne muskurana bhi tumhare liye sadqa hai. | نبی صلی اللہ علیہ وسلم نے فرمایا: اپنے بھائی کے سامنے مسکرانا بھی تمہارے لیے صدقہ ہے۔
city | Bhoole bhatke ko raasta batana, sadqa hai. | بھٹکے ہوئے کو راستہ بتانا، صدقہ ہے۔
road | Raaste se pathar ya kaanta hata dena, sadqa hai. | راستے سے پتھر یا کانٹا ہٹا دینا، صدقہ ہے۔
water | Apne dol se bhai ke bartan mein paani daal dena, sadqa hai. | اپنے ڈول سے بھائی کے برتن میں پانی ڈال دینا، صدقہ ہے۔
garden | Har din, har jagah, neki ka mauqa. | ہر دن، ہر جگہ، نیکی کا موقع۔
night | Aaj kisi ko muskura kar milo. Aur ye video us ko bhejo jo hamesha muskurata hai. | آج کسی کو مسکرا کر ملیں۔ اور یہ ویڈیو اس کو بھیجیں جو ہمیشہ مسکراتا ہے۔
'''),
'jannat-salam': dict(cover=['MADINAH PAHUNCH KAR', 'PEHLI BAAT KYA KAHI?'], post='Madinah pahunch kar Nabi ﷺ ne sab se pehle kya farmaya? 3 kaam aur salamati se jannat.', beats='''
desert | Jab Nabi ﷺ Madinah pahunche, log daud kar aap ki taraf aaye. | جب نبی صلی اللہ علیہ وسلم مدینہ پہنچے، لوگ دوڑ کر آپ کی طرف آئے۔
mosque | Abdullah bin Salam bhi dekhne aaye. Chehra dekha, to samajh gaye, ye kisi jhoote ka chehra nahi. | عبد اللہ بن سلام بھی دیکھنے آئے۔ چہرہ دیکھا، تو سمجھ گئے، یہ کسی جھوٹے کا چہرہ نہیں۔
light | Aur pehli baat jo unhon ne suni, woh ye thi: | اور پہلی بات جو انہوں نے سنی، وہ یہ تھی:
city | Aye logo, salam ko phailao. | اے لوگو، سلام کو پھیلاؤ۔
lamp | Khana khilao. | کھانا کھلاؤ۔
night | Aur raat ko namaz parho, jab log so rahe hon. | اور رات کو نماز پڑھو، جب لوگ سو رہے ہوں۔
garden | Tum salamati ke saath jannat mein daakhil ho jaoge. | تم سلامتی کے ساتھ جنت میں داخل ہو جاؤ گے۔
night | Shuruaat salam se karo. Comment mein Assalamu Alaikum likho. | شروعات سلام سے کریں۔ کمنٹ میں السلام علیکم لکھیں۔
'''),
'harf-10-neki': dict(cover=['EK HARF', '10 NEKIYAN'], post='Qur\'an ka ek harf aur 10 nekiyan. Ek page mein kitni hongi? Comment mein hisaab lagao.', beats='''
quran | Qur'an ka sirf ek harf. | قرآن کا صرف ایک حرف۔
light | Aur das nekiyan. | اور دس نیکیاں۔
mosque | Nabi ﷺ ne farmaya: jo Qur'an ka ek harf parhe, us ke liye ek neki hai, aur ek neki das ke barabar. | نبی صلی اللہ علیہ وسلم نے فرمایا: جو قرآن کا ایک حرف پڑھے، اس کے لیے ایک نیکی ہے، اور ایک نیکی دس کے برابر۔
quran | Main nahi kehta ke Alif Laam Meem ek harf hai. | میں نہیں کہتا کہ الف لام میم ایک حرف ہے۔
quran | Balke Alif ek harf, Laam ek harf, aur Meem ek harf. | بلکہ الف ایک حرف، لام ایک حرف، اور میم ایک حرف۔
night | Ab socho, ek page parhne mein kitni nekiyan hain. | اب سوچیں، ایک صفحہ پڑھنے میں کتنی نیکیاں ہیں۔
lamp | Aaj sirf ek page. Aur ye kisi ko bhejo. | آج صرف ایک صفحہ۔ اور یہ کسی کو بھیجیں۔
'''),
'mulk': dict(cover=['EK SURAH JO', 'SIFARISH KARTI RAHI'], post='Qur\'an ki ek surah ne ek aadmi ki sifarish ki, yahan tak ke woh bakhsh diya gaya. Sirf 30 ayat.', beats='''
night | Qur'an mein ek surah hai, jo ek aadmi ki sifarish karti rahi. | قرآن میں ایک سورت ہے، جو ایک آدمی کی سفارش کرتی رہی۔
light | Yahan tak ke us ko maaf kar diya gaya. | یہاں تک کہ اسے معاف کر دیا گیا۔
mosque | Nabi ﷺ ne farmaya: woh tees ayat ki surah hai. | نبی صلی اللہ علیہ وسلم نے فرمایا: وہ تیس آیات کی سورت ہے۔
quran | Tabarakalladhi biyadihil mulk. Surah Al-Mulk. | تبارک الذی بیدہ الملک۔ سورۃ الملک۔
time | Sirf tees ayat. Taqreeban paanch minute. | صرف تیس آیات۔ تقریباً پانچ منٹ۔
lamp | Raat ko sone se pehle parho. | رات کو سونے سے پہلے پڑھیں۔
night | Aaj raat se shuru karo. Comment mein likho: InshaAllah. | آج رات سے شروع کریں۔ کمنٹ میں لکھیں: ان شاء اللہ۔
'''),
'kahf-10': dict(cover=['DAJJAL KA FITNA', 'AUR 10 AYAT'], post='Dajjal ka fitna sab se bara fitna hai. Nabi ﷺ ne us se hifazat ka tareeqa bataya.', beats='''
storm | Duniya ka sab se bara fitna aane wala hai. Dajjal. | دنیا کا سب سے بڑا فتنہ آنے والا ہے۔ دجال۔
dark | Har nabi ne apni ummat ko us se daraya. | ہر نبی نے اپنی امت کو اس سے ڈرایا۔
light | Lekin Nabi ﷺ ne hifazat ka tareeqa bhi bata diya. | لیکن نبی صلی اللہ علیہ وسلم نے حفاظت کا طریقہ بھی بتا دیا۔
quran | Jo Surah Kahf ki pehli das ayat yaad kar le, woh Dajjal se bacha liya jayega. | جو سورۃ الکہف کی پہلی دس آیات یاد کر لے، وہ دجال سے بچا لیا جائے گا۔
time | Roz ek ayat. Sirf das din. | روز ایک آیت۔ صرف دس دن۔
lamp | Zikartone app ke Hifz mein plan bana lo. | ذکرٹون ایپ کے حفظ میں منصوبہ بنا لیں۔
night | Das din, das ayat. Shuru karein? Comment mein haan likho. | دس دن، دس آیات۔ شروع کریں؟ کمنٹ میں ہاں لکھیں۔
'''),
'durood-10': dict(cover=['AAP 1 BHEJO', 'ALLAH 10 BHEJE'], post='Aap ek baar bhejo, Allah das rehmatein bhejta hai. Abhi comment mein durood likho.', beats='''
light | Aap ek bhejo. Allah das bhejta hai. | آپ ایک بھیجیں۔ اللہ دس بھیجتا ہے۔
mosque | Nabi ﷺ ne farmaya: jo mujh par ek baar durood bheje, | نبی صلی اللہ علیہ وسلم نے فرمایا: جو مجھ پر ایک بار درود بھیجے،
garden | Allah us par das rehmatein bhejta hai. | اللہ اس پر دس رحمتیں بھیجتا ہے۔
quran | Allahumma salli ala Muhammad. | اللہم صل علی محمد۔
time | Sirf do second. | صرف دو سیکنڈ۔
night | Aur Juma ke din, aur zyada. | اور جمعہ کے دن، اور زیادہ۔
light | Abhi comment mein durood likho. | ابھی کمنٹ میں درود لکھیں۔
'''),
'wudu-gunah': dict(cover=['WUDU KE PAANI KE SAATH', 'KYA GIRTA HAI?'], post='Wudu ke har qatre ke saath kuch gir raha hota hai. Agli dafa wudu karte hue ye yaad rakhna.', beats='''
water | Wudu ke har qatre ke saath kuch gir raha hota hai. | وضو کے ہر قطرے کے ساتھ کچھ گر رہا ہوتا ہے۔
dark | Jaante ho kya? | جانتے ہیں کیا؟
mosque | Nabi ﷺ ne farmaya: jab banda wudu mein chehra dhota hai, | نبی صلی اللہ علیہ وسلم نے فرمایا: جب بندہ وضو میں چہرہ دھوتا ہے،
water | to aankhon se kiye gaye gunah paani ke saath nikal jaate hain. | تو آنکھوں سے کیے گئے گناہ پانی کے ساتھ نکل جاتے ہیں۔
water | Haath dhota hai, to haathon ke gunah nikal jaate hain. | ہاتھ دھوتا ہے، تو ہاتھوں کے گناہ نکل جاتے ہیں۔
rain | Pair dhota hai, to pairon ke gunah. | پاؤں دھوتا ہے، تو پاؤں کے گناہ۔
light | Yahan tak ke woh gunahon se paak ho kar nikalta hai. | یہاں تک کہ وہ گناہوں سے پاک ہو کر نکلتا ہے۔
night | Agli dafa wudu karte hue ye yaad rakhna. Aur ye kisi ko bhejo. | اگلی دفعہ وضو کرتے ہوئے یہ یاد رکھیں۔ اور یہ کسی کو بھیجیں۔
'''),
'fajr-hifazat': dict(cover=['FAJR PARHI?', 'TO AAJ AAP KIS KI HIFAZAT MEIN HO?'], post='Fajr parhi? To aaj aap kis ki hifazat mein ho? Kal ki Fajr ka wada comment mein.', beats='''
night | Subah ka andhera. Sab so rahe hain. | صبح کا اندھیرا۔ سب سو رہے ہیں۔
mosque | Aur ek shakhs uth kar Fajr parhta hai. | اور ایک شخص اٹھ کر فجر پڑھتا ہے۔
light | Nabi ﷺ ne farmaya: jis ne subah ki namaz parhi, woh Allah ki zimmedari mein hai. | نبی صلی اللہ علیہ وسلم نے فرمایا: جس نے صبح کی نماز پڑھی، وہ اللہ کی ذمہ داری میں ہے۔
city | Poora din. Allah ki hifazat mein. | پورا دن۔ اللہ کی حفاظت میں۔
time | Do alarm lagao. Phone door rakho. | دو الارم لگائیں۔ فون دور رکھیں۔
night | Aur raat ko jaldi so jao. | اور رات کو جلدی سو جائیں۔
light | Kal ki Fajr ka wada? Comment mein likho: InshaAllah. | کل کی فجر کا وعدہ؟ کمنٹ میں لکھیں: ان شاء اللہ۔
'''),
'isha-fajr-jamaat': dict(cover=['POORI RAAT KI IBADAT', 'SIRF 2 NAMAZON SE'], post='Poori raat ki ibadat ka sawab, sirf 2 namazon se. Kaunsi 2?', beats='''
night | Poori raat ibadat karna, mushkil lagta hai na? | پوری رات عبادت کرنا، مشکل لگتا ہے نا؟
light | Lekin ek aasaan raasta hai. | لیکن ایک آسان راستہ ہے۔
mosque | Nabi ﷺ ne farmaya: jis ne Isha jamaat se parhi, goya us ne aadhi raat ibadat ki. | نبی صلی اللہ علیہ وسلم نے فرمایا: جس نے عشاء جماعت سے پڑھی، گویا اس نے آدھی رات عبادت کی۔
light | Aur jis ne Fajr bhi jamaat se parhi, goya us ne poori raat ibadat ki. | اور جس نے فجر بھی جماعت سے پڑھی، گویا اس نے پوری رات عبادت کی۔
time | Apni masjid ka jamaat time pata karo. | اپنی مسجد کا جماعت کا وقت معلوم کریں۔
lamp | Zikartone app mein My Masjid se jamaat ka reminder lag jata hai. | ذکرٹون ایپ میں مائی مسجد سے جماعت کا ریمائنڈر لگ جاتا ہے۔
night | Aaj Isha masjid mein. Kaun kaun saath hai? | آج عشاء مسجد میں۔ کون کون ساتھ ہے؟
'''),
'gheebat': dict(cover=['SACH BAAT KEHNA', 'BHI GUNAH?'], post='Sach baat kehna bhi gunah ho sakta hai? Nabi ﷺ ne gheebat ka matlab khud samjhaya.', beats='''
city | Sach baat kehna bhi gunah ho sakta hai? | سچ بات کہنا بھی گناہ ہو سکتا ہے؟
dark | Haan. Suno kaise. | ہاں۔ سنیں کیسے۔
mosque | Nabi ﷺ ne sahaba se poocha: jaante ho gheebat kya hai? | نبی صلی اللہ علیہ وسلم نے صحابہ سے پوچھا: جانتے ہو غیبت کیا ہے؟
light | Farmaya: apne bhai ka aisa zikr karna, jo use bura lage. | فرمایا: اپنے بھائی کا ایسا ذکر کرنا، جو اسے برا لگے۔
storm | Poocha gaya: agar woh baat us mein waqai ho? | پوچھا گیا: اگر وہ بات اس میں واقعی ہو؟
fire | Farmaya: agar ho, to yahi gheebat hai. Aur agar na ho, to tum ne us par bohtan baandha. | فرمایا: اگر ہو، تو یہی غیبت ہے۔ اور اگر نہ ہو، تو تم نے اس پر بہتان باندھا۔
lamp | Majlis mein kisi ki burai ho, to baat badal do. | مجلس میں کسی کی برائی ہو، تو بات بدل دیں۔
night | Aaj kisi ki burai nahi. Ye apne group mein bhejo. | آج کسی کی برائی نہیں۔ یہ اپنے گروپ میں بھیجیں۔
'''),
'mayoos-na-ho': dict(cover=['GUNAH BOHAT ZYADA HAIN?', 'YE AYAT SIRF AAP KE LIYE'], post='Lagta hai gunah bohat zyada hain aur Allah maaf nahi karega? Ye ayat aap ke liye hai. Surah Az-Zumar 53.', beats='''
rain | Lagta hai gunah bohat zyada ho gaye hain? | لگتا ہے گناہ بہت زیادہ ہو گئے ہیں؟
dark | Lagta hai ab Allah maaf nahi karega? | لگتا ہے اب اللہ معاف نہیں کرے گا؟
light | To ye ayat aap ke liye hai. | تو یہ آیت آپ کے لیے ہے۔
night | Allah farmata hai: aye mere bando, jinhon ne apni jaanon par zyadti ki hai, | اللہ فرماتا ہے: اے میرے بندو، جنہوں نے اپنی جانوں پر زیادتی کی ہے،
light | Allah ki rehmat se mayoos na ho. | اللہ کی رحمت سے مایوس نہ ہو۔
garden | Yaqeenan Allah saare gunah maaf kar deta hai. | یقیناً اللہ سارے گناہ معاف کر دیتا ہے۔
light | Beshak woh bohat bakhshne wala, bohat reham karne wala hai. | بیشک وہ بہت بخشنے والا، بہت رحم کرنے والا ہے۔
night | Darwaza abhi khula hai. Ye kisi ko bhejo, jise aaj ye sunna hai. | دروازہ ابھی کھلا ہے۔ یہ کسی کو بھیجیں، جسے آج یہ سننا ہے۔
'''),
}


def beats(sid):
    out = []
    for line in RAW[sid]['beats'].strip().splitlines():
        tag, roman, urdu = [x.strip() for x in line.split('|')]
        out.append((tag, roman, urdu))
    return out


if __name__ == '__main__':
    import stories
    tags = {l.split()[0] for l in open('assets/clips.txt') if l.strip() and not l.startswith('#')}
    ids = [s['id'] for s in stories.S]
    assert list(RAW) == ids, 'same ids and order as stories.py'
    for sid in ids:
        b = beats(sid)
        assert 6 <= len(b) <= 11, (sid, len(b))
        for t, r, u in b:
            assert t in tags, (sid, t)
            assert r and u, sid
        words = sum(len(u.split()) for _, _, u in b)
        print(f'{sid:20s} beats {len(b):2d}  urdu words {words:3d}  ~{words / 2.3:4.0f}s')
    print('ok', len(ids))
