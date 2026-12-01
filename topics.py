"""Question banks for the mixed reels: Prophets, Duas and Seerah.
Every question carries its source (Qur'an ayah or a sahih hadith), shown on screen with the answer.
Format: (question, correct answer, [3 wrong answers], source, arabic text or '')."""
import random

PROPHETS = [
    ("Kis nabi ke liye samandar mein raasta ban gaya?", "Musa (AS)", ["Isa (AS)", "Nuh (AS)", "Yunus (AS)"], "Surah Ash-Shu'ara 26:63", ""),
    ("Kis nabi ko machhli ne nigal liya tha?", "Yunus (AS)", ["Musa (AS)", "Nuh (AS)", "Ayyub (AS)"], "Surah As-Saffat 37:142", ""),
    ("Kis nabi ne Allah ke hukm se kashti banayi?", "Nuh (AS)", ["Ibrahim (AS)", "Hud (AS)", "Musa (AS)"], "Surah Hud 11:37", ""),
    ("Kis nabi ke liye aag thandi aur salamati wali ban gayi?", "Ibrahim (AS)", ["Musa (AS)", "Isa (AS)", "Lut (AS)"], "Surah Al-Anbiya 21:69", ""),
    ("Kis nabi ko bhaiyon ne kuen mein daal diya tha?", "Yusuf (AS)", ["Yaqub (AS)", "Ismail (AS)", "Harun (AS)"], "Surah Yusuf 12:15", ""),
    ("Kis nabi ki qaum ko 'Allah ki oontni' nishani mein di gayi?", "Salih (AS)", ["Hud (AS)", "Shu'aib (AS)", "Lut (AS)"], "Surah Al-A'raf 7:73", ""),
    ("Kis nabi ko parindon ki boli sikhayi gayi?", "Sulaiman (AS)", ["Dawud (AS)", "Yusuf (AS)", "Idris (AS)"], "Surah An-Naml 27:16", ""),
    ("Kis nabi ke liye loha naram kar diya gaya?", "Dawud (AS)", ["Sulaiman (AS)", "Nuh (AS)", "Zakariya (AS)"], "Surah Saba 34:10", ""),
    ("Kis nabi ne maa ki god mein logon se baat ki?", "Isa (AS)", ["Yahya (AS)", "Musa (AS)", "Ismail (AS)"], "Surah Maryam 19:29-30", ""),
    ("Kis nabi ne khwab mein apne bete ko qurbaan karte dekha?", "Ibrahim (AS)", ["Yaqub (AS)", "Nuh (AS)", "Zakariya (AS)"], "Surah As-Saffat 37:102", ""),
    ("Bimari mein bemisaal sabr ke liye kaunse nabi mashhoor hain?", "Ayyub (AS)", ["Yunus (AS)", "Yusuf (AS)", "Idris (AS)"], "Surah Sad 38:44", ""),
    ("Kis nabi ki qaum naap tol mein kami karti thi?", "Shu'aib (AS)", ["Salih (AS)", "Hud (AS)", "Lut (AS)"], "Surah Hud 11:84", ""),
    ("Zaboor kis nabi ko di gayi?", "Dawud (AS)", ["Musa (AS)", "Isa (AS)", "Sulaiman (AS)"], "Surah An-Nisa 4:163", ""),
    ("Injeel kis nabi ko di gayi?", "Isa (AS)", ["Musa (AS)", "Dawud (AS)", "Yahya (AS)"], "Surah Al-Ma'idah 5:46", ""),
    ("Kaaba ki deewarein Ibrahim (AS) ne kis bete ke saath uthayin?", "Ismail (AS)", ["Ishaq (AS)", "Yaqub (AS)", "Lut (AS)"], "Surah Al-Baqarah 2:127", ""),
    ("Allah ne kis nabi ko apna 'Khalil' (dost) banaya?", "Ibrahim (AS)", ["Musa (AS)", "Nuh (AS)", "Isa (AS)"], "Surah An-Nisa 4:125", ""),
    ("Allah ne kis nabi se baraah-e-raast kalaam kiya?", "Musa (AS)", ["Ibrahim (AS)", "Nuh (AS)", "Yusuf (AS)"], "Surah An-Nisa 4:164", ""),
    ("Kis nabi ki laathi saanp ban gayi?", "Musa (AS)", ["Harun (AS)", "Sulaiman (AS)", "Salih (AS)"], "Surah Ta-Ha 20:20", ""),
    ("Qur'an ne kis nabi ke qisse ko 'sab se behtareen qissa' kaha?", "Yusuf (AS)", ["Musa (AS)", "Ibrahim (AS)", "Nuh (AS)"], "Surah Yusuf 12:3", ""),
    ("Qaum-e-Aad ki taraf kaunse nabi bheje gaye?", "Hud (AS)", ["Salih (AS)", "Shu'aib (AS)", "Lut (AS)"], "Surah Al-A'raf 7:65", ""),
    ("Qaum-e-Samood ki taraf kaunse nabi bheje gaye?", "Salih (AS)", ["Hud (AS)", "Nuh (AS)", "Shu'aib (AS)"], "Surah Al-A'raf 7:73", ""),
    ("Madyan walon ki taraf kaunse nabi bheje gaye?", "Shu'aib (AS)", ["Musa (AS)", "Hud (AS)", "Salih (AS)"], "Surah Al-A'raf 7:85", ""),
    ("Budhapay mein dua ki to kis nabi ko Yahya (AS) jaisa beta mila?", "Zakariya (AS)", ["Ibrahim (AS)", "Yaqub (AS)", "Imran"], "Surah Maryam 19:7", ""),
    ("Maryam (AS) ki dekh bhaal kis nabi ke zimme thi?", "Zakariya (AS)", ["Yahya (AS)", "Isa (AS)", "Harun (AS)"], "Surah Aal-e-Imran 3:37", ""),
    ("Jinnat kis nabi ke hukm se kaam karte the?", "Sulaiman (AS)", ["Dawud (AS)", "Musa (AS)", "Idris (AS)"], "Surah Saba 34:12", ""),
    ("Jaloot ko kis ne qatl kiya?", "Dawud (AS)", ["Sulaiman (AS)", "Musa (AS)", "Harun (AS)"], "Surah Al-Baqarah 2:251", ""),
    ("Kis nabi ka beta toofan mein doob gaya?", "Nuh (AS)", ["Ibrahim (AS)", "Yaqub (AS)", "Hud (AS)"], "Surah Hud 11:43", ""),
    ("'Zun-Noon' (machhli wale) kis nabi ko kaha gaya?", "Yunus (AS)", ["Ayyub (AS)", "Nuh (AS)", "Musa (AS)"], "Surah Al-Anbiya 21:87", ""),
    ("Allah ne kis nabi ko 'buland maqam' par uthaya?", "Idris (AS)", ["Ibrahim (AS)", "Nuh (AS)", "Adam (AS)"], "Surah Maryam 19:56-57", ""),
    ("Kis nabi ne Allah ke hukm se murdon ko zinda kiya?", "Isa (AS)", ["Musa (AS)", "Ibrahim (AS)", "Sulaiman (AS)"], "Surah Aal-e-Imran 3:49", ""),
    ("Yeh dua kis nabi ne machhli ke pet mein ki?", "Yunus (AS)", ["Ayyub (AS)", "Nuh (AS)", "Yusuf (AS)"], "Surah Al-Anbiya 21:87", "لَا إِلَٰهَ إِلَّا أَنتَ سُبْحَانَكَ إِنِّي كُنتُ مِنَ الظَّالِمِينَ"),
    ("Yeh dua kis nabi ki hai?", "Musa (AS)", ["Harun (AS)", "Ibrahim (AS)", "Isa (AS)"], "Surah Ta-Ha 20:25", "رَبِّ اشْرَحْ لِي صَدْرِي"),
    ("Qur'an mein yeh dua kis ne ki?", "Adam aur Hawwa", ["Nuh (AS)", "Ibrahim (AS)", "Yunus (AS)"], "Surah Al-A'raf 7:23", "رَبَّنَا ظَلَمْنَا أَنفُسَنَا"),
    ("Farishton ko kis nabi ke aage sajda karne ka hukm hua?", "Adam (AS)", ["Nuh (AS)", "Ibrahim (AS)", "Idris (AS)"], "Surah Al-Baqarah 2:34", ""),
    ("Musa (AS) ke kaunse bhai unke madadgar aur nabi bane?", "Harun (AS)", ["Yusuf (AS)", "Ismail (AS)", "Ishaq (AS)"], "Surah Ta-Ha 20:29-30", ""),
    ("Yusuf (AS) ke walid kaunse nabi the?", "Yaqub (AS)", ["Ibrahim (AS)", "Ishaq (AS)", "Ismail (AS)"], "Surah Yusuf 12:4-6", ""),
    ("Ibrahim (AS) ki biwi Sarah ko kis bete ki khushkhabri mili?", "Ishaq (AS)", ["Ismail (AS)", "Yaqub (AS)", "Lut (AS)"], "Surah Hud 11:71", ""),
    ("Kis nabi ke saamne Firaun ke jaadugar haar gaye?", "Musa (AS)", ["Harun (AS)", "Yusuf (AS)", "Sulaiman (AS)"], "Surah Al-A'raf 7:117-120", ""),
    ("Hawa kis nabi ke taabe kar di gayi?", "Sulaiman (AS)", ["Dawud (AS)", "Nuh (AS)", "Hud (AS)"], "Surah Al-Anbiya 21:81", ""),
    ("Pahaar aur parinde kis nabi ke saath tasbeeh karte the?", "Dawud (AS)", ["Sulaiman (AS)", "Yunus (AS)", "Zakariya (AS)"], "Surah Al-Anbiya 21:79", ""),
    ("Saba ki malika ko khat kis nabi ne bheja?", "Sulaiman (AS)", ["Dawud (AS)", "Musa (AS)", "Yusuf (AS)"], "Surah An-Naml 27:28-30", ""),
    ("Hud-hud parinda kis nabi ke lashkar mein tha?", "Sulaiman (AS)", ["Dawud (AS)", "Nuh (AS)", "Salih (AS)"], "Surah An-Naml 27:20", ""),
    ("Kis nabi ne hazaar mein pachaas kam saal qaum mein guzaare?", "Nuh (AS)", ["Adam (AS)", "Ibrahim (AS)", "Hud (AS)"], "Surah Al-Ankabut 29:14", ""),
    ("Kis nabi ki qaum par pattharon ki baarish hui?", "Lut (AS)", ["Shu'aib (AS)", "Salih (AS)", "Nuh (AS)"], "Surah Hud 11:82", ""),
    ("Kis nabi ki biwi azaab mein peeche reh gayi?", "Lut (AS)", ["Ibrahim (AS)", "Musa (AS)", "Yusuf (AS)"], "Surah Hud 11:81", ""),
    ("Khatam-un-Nabiyyin (aakhri nabi) kaun hain?", "Muhammad ﷺ", ["Isa (AS)", "Musa (AS)", "Ibrahim (AS)"], "Surah Al-Ahzab 33:40", ""),
    ("Kis nabi ne 'Ahmad' naam ke rasool ki khushkhabri di?", "Isa (AS)", ["Musa (AS)", "Ibrahim (AS)", "Yahya (AS)"], "Surah As-Saff 61:6", ""),
    ("Yusuf (AS) ne qaid mein kis cheez ki tabeer batayi?", "Khwab", ["Sitare", "Baarish", "Sikke"], "Surah Yusuf 12:36-41", ""),
    ("Musa (AS) ne kis bande se ilm seekhne ka safar kiya?", "Khizr", ["Harun (AS)", "Shu'aib (AS)", "Luqman"], "Surah Al-Kahf 18:65, Sahih Bukhari 122", ""),
    ("Kis nabi ka chehra dekh kar auraton ne haath kaat liye?", "Yusuf (AS)", ["Musa (AS)", "Sulaiman (AS)", "Dawud (AS)"], "Surah Yusuf 12:31", ""),
]

DUAS = [
    ("Yeh dua kab parhte hain?", "Sone se pehle", ["Neend se jaag kar", "Khana khane ke baad", "Ghar se nikalte waqt"], "Sahih Bukhari 6324", "بِاسْمِكَ اللَّهُمَّ أَمُوتُ وَأَحْيَا"),
    ("Yeh dua kab parhte hain?", "Neend se jaag kar", ["Sone se pehle", "Masjid jaate waqt", "Sawari par baith kar"], "Sahih Bukhari 6324", "الْحَمْدُ لِلَّهِ الَّذِي أَحْيَانَا بَعْدَ مَا أَمَاتَنَا وَإِلَيْهِ النُّشُورُ"),
    ("Yeh dua kab parhte hain?", "Bait-ul-khala se nikal kar", ["Bait-ul-khala jaate waqt", "Wudu ke baad", "Khana khane ke baad"], "Abu Dawud 30, Tirmidhi 7", "غُفْرَانَكَ"),
    ("Yeh dua kab parhte hain?", "Bait-ul-khala jaate waqt", ["Bait-ul-khala se nikal kar", "Ghar mein dakhil ho kar", "Sone se pehle"], "Sahih Bukhari 142", "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْخُبُثِ وَالْخَبَائِثِ"),
    ("Yeh dua kab parhte hain?", "Ghar se nikalte waqt", ["Ghar mein dakhil ho kar", "Sone se pehle", "Masjid se nikal kar"], "Abu Dawud 5095, Tirmidhi 3426", "بِسْمِ اللَّهِ تَوَكَّلْتُ عَلَى اللَّهِ وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ"),
    ("Yeh dua kab parhte hain?", "Masjid mein dakhil ho kar", ["Masjid se nikal kar", "Ghar se nikalte waqt", "Wudu ke baad"], "Sahih Muslim 713", "اللَّهُمَّ افْتَحْ لِي أَبْوَابَ رَحْمَتِكَ"),
    ("Yeh dua kab parhte hain?", "Masjid se nikal kar", ["Masjid mein dakhil ho kar", "Namaz shuru karte waqt", "Sone se pehle"], "Sahih Muslim 713", "اللَّهُمَّ إِنِّي أَسْأَلُكَ مِنْ فَضْلِكَ"),
    ("Yeh dua kab parhte hain?", "Sawari par baith kar", ["Ghar mein dakhil ho kar", "Barish mein", "Khana shuru karte waqt"], "Surah Az-Zukhruf 43:13, Sahih Muslim 1342", "سُبْحَانَ الَّذِي سَخَّرَ لَنَا هَٰذَا وَمَا كُنَّا لَهُ مُقْرِنِينَ"),
    ("Yeh dua kab parhte hain?", "Barish hote waqt", ["Aandhi mein", "Sawari par baith kar", "Iftar ke waqt"], "Sahih Bukhari 1032", "اللَّهُمَّ صَيِّبًا نَافِعًا"),
    ("Yeh kab kaha jata hai?", "Chheenkne wale ke jawab mein", ["Kisi ki wafat par", "Mehmaan ke aane par", "Bimaar ko dekh kar"], "Sahih Bukhari 6224", "يَرْحَمُكَ اللَّهُ"),
    ("Yeh dua kab parhte hain?", "Farz namaz ke baad", ["Namaz shuru karte waqt", "Ruku mein", "Wudu se pehle"], "Sahih Muslim 591", "اللَّهُمَّ أَنْتَ السَّلَامُ وَمِنْكَ السَّلَامُ تَبَارَكْتَ يَا ذَا الْجَلَالِ وَالْإِكْرَامِ"),
    ("Yeh dua kab parhte hain?", "Roza iftar karne par", ["Sehri ke waqt", "Khana shuru karte waqt", "Sone se pehle"], "Abu Dawud 2357", "ذَهَبَ الظَّمَأُ وَابْتَلَّتِ الْعُرُوقُ وَثَبَتَ الْأَجْرُ إِنْ شَاءَ اللَّهُ"),
    ("Yeh tasbeeh namaz mein kahan parhte hain?", "Ruku mein", ["Sajde mein", "Tashahhud mein", "Qiyam mein"], "Sahih Muslim 772", "سُبْحَانَ رَبِّيَ الْعَظِيمِ"),
    ("Yeh tasbeeh namaz mein kahan parhte hain?", "Sajde mein", ["Ruku mein", "Qiyam mein", "Salaam ke baad"], "Sahih Muslim 772", "سُبْحَانَ رَبِّيَ الْأَعْلَى"),
    ("Imam yeh kab kehta hai?", "Ruku se uthte waqt", ["Sajde mein jaate waqt", "Namaz shuru karte waqt", "Salaam pherte waqt"], "Sahih Bukhari 789", "سَمِعَ اللَّهُ لِمَنْ حَمِدَهُ"),
    ("Yeh dua namaz mein kab parhte hain?", "Do sajdon ke darmiyan", ["Ruku mein", "Takbeer ke baad", "Salaam ke baad"], "Abu Dawud 874, Ibn Majah 897", "رَبِّ اغْفِرْ لِي"),
    ("Yeh dua kis ke liye hai?", "Khana khilane wale ke liye", ["Bimaar ke liye", "Musafir ke liye", "Walidain ke liye"], "Sahih Muslim 2042", "اللَّهُمَّ بَارِكْ لَهُمْ فِيمَا رَزَقْتَهُمْ وَاغْفِرْ لَهُمْ وَارْحَمْهُمْ"),
    ("Yeh dua kab parhte hain?", "Kisi nayi jagah theher kar", ["Masjid mein dakhil ho kar", "Neend se jaag kar", "Barish mein"], "Sahih Muslim 2708", "أَعُوذُ بِكَلِمَاتِ اللَّهِ التَّامَّاتِ مِنْ شَرِّ مَا خَلَقَ"),
    ("Yeh dua kab parhte hain?", "Wudu ke baad", ["Wudu se pehle", "Azaan ke baad", "Namaz ke baad"], "Sahih Muslim 234", "أَشْهَدُ أَنْ لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ"),
    ("Yeh kab kaha jata hai?", "Bimaar ki iyadat par", ["Chheenk aane par", "Safar par jaate waqt", "Gussa aane par"], "Sahih Bukhari 3616", "لَا بَأْسَ طَهُورٌ إِنْ شَاءَ اللَّهُ"),
    ("Hadith ke mutabiq yeh gussa aane par parhte hain. Yeh kya hai?", "Shaitan se panah", ["Maafi ki dua", "Shukr ki dua", "Rizq ki dua"], "Sahih Bukhari 3282", "أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ"),
    ("Yeh dua kab parhte hain?", "Sakht pareshani mein", ["Khushi ki khabar par", "Khana khane ke baad", "Sone se pehle"], "Sahih Bukhari 6346", "لَا إِلَهَ إِلَّا اللَّهُ الْعَظِيمُ الْحَلِيمُ"),
    ("Yeh dua kab parhte hain?", "Majlis khatam hone par", ["Majlis shuru hone par", "Neend se jaag kar", "Ghar se nikalte waqt"], "Tirmidhi 3433", "سُبْحَانَكَ اللَّهُمَّ وَبِحَمْدِكَ أَشْهَدُ أَنْ لَا إِلَهَ إِلَّا أَنْتَ أَسْتَغْفِرُكَ وَأَتُوبُ إِلَيْكَ"),
    ("Yeh kab kaha jata hai?", "Musibat ya wafat ki khabar par", ["Khana khane se pehle", "Chheenk aane par", "Barish mein"], "Surah Al-Baqarah 2:156", "إِنَّا لِلَّهِ وَإِنَّا إِلَيْهِ رَاجِعُونَ"),
    ("Is dua mein kya maanga gaya hai?", "Ilm mein izafa", ["Rizq mein barkat", "Sehat", "Maal"], "Surah Ta-Ha 20:114", "رَبِّ زِدْنِي عِلْمًا"),
    ("Is dua mein kya maanga gaya hai?", "Duniya aur aakhirat ki bhalai", ["Sirf duniya ki daulat", "Lambi umar", "Bacche"], "Surah Al-Baqarah 2:201", "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ"),
    ("Is dua mein kis ke liye rehmat maangi gayi hai?", "Walidain", ["Bacche", "Dost", "Padosi"], "Surah Al-Isra 17:24", "رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا"),
    ("Is dua mein kya maanga gaya hai?", "Ghar walon se aankhon ki thandak", ["Naya ghar", "Safar mein asaani", "Qarz se nijaat"], "Surah Al-Furqan 25:74", "رَبَّنَا هَبْ لَنَا مِنْ أَزْوَاجِنَا وَذُرِّيَّاتِنَا قُرَّةَ أَعْيُنٍ"),
    ("Is dua mein kis cheez se panah maangi gayi hai?", "Fikr aur gham", ["Bhook", "Sardi", "Andhera"], "Sahih Bukhari 6369", "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَنِ"),
    ("Is kalimah ka matlab kya hai?", "Allah hamein kaafi hai", ["Allah sab se bara hai", "Allah paak hai", "Allah ka shukr hai"], "Surah Aal-e-Imran 3:173", "حَسْبُنَا اللَّهُ وَنِعْمَ الْوَكِيلُ"),
    ("Hadith mein is dua ko kya kaha gaya hai?", "Sayyid-ul-Istighfar", ["Dua-e-Qunoot", "Ayat-ul-Kursi", "Dua-e-Safar"], "Sahih Bukhari 6306", "اللَّهُمَّ أَنْتَ رَبِّي لَا إِلَهَ إِلَّا أَنْتَ خَلَقْتَنِي وَأَنَا عَبْدُكَ"),
    ("Is dua mein kya maanga gaya hai?", "Seena khol dena", ["Maal mein barkat", "Dushman par fatah", "Barish"], "Surah Ta-Ha 20:25", "رَبِّ اشْرَحْ لِي صَدْرِي"),
    ("Is dua mein kya maanga gaya hai?", "Hidayat ke baad dil na tedha ho", ["Lambi umar", "Naya ghar", "Achhi naukri"], "Surah Aal-e-Imran 3:8", "رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا"),
    ("Qur'an ke mutabiq yeh kab kehna chahiye?", "Aainda kisi kaam ke irade par", ["Khana khate waqt", "Sote waqt", "Chheenk aane par"], "Surah Al-Kahf 18:23-24", "إِنْ شَاءَ اللَّهُ"),
]

SEERAH = [
    ("Nabi ﷺ kis shehar mein paida hue?", "Makkah", ["Madinah", "Taif", "Yerusalem"], "Seerat-un-Nabi ﷺ", ""),
    ("Nabi ﷺ ke walid ka naam kya tha?", "Abdullah", ["Abu Talib", "Abdul Muttalib", "Hamzah"], "Seerat-un-Nabi ﷺ", ""),
    ("Nabi ﷺ ki walida ka naam kya tha?", "Aaminah", ["Khadijah", "Halimah", "Fatimah"], "Seerat-un-Nabi ﷺ", ""),
    ("Pehli wahi kis ghaar mein aayi?", "Ghaar-e-Hira", ["Ghaar-e-Saur", "Ghaar-e-Uhud", "Ghaar-e-Kahf"], "Sahih Bukhari 3", ""),
    ("Sab se pehle kis surah ki ayaat nazil hui?", "Al-Alaq", ["Al-Fatiha", "Al-Muddaththir", "Al-Ikhlas"], "Sahih Bukhari 3", ""),
    ("Nabi ﷺ ko nabuwwat kis umar mein mili?", "40 saal", ["25 saal", "30 saal", "53 saal"], "Sahih Bukhari 3902", ""),
    ("Nabi ﷺ ne Makkah mein kitne saal dawat di?", "13 saal", ["10 saal", "8 saal", "23 saal"], "Sahih Bukhari 3902", ""),
    ("Hijrat ke baad Nabi ﷺ Madinah mein kitne saal rahe?", "10 saal", ["13 saal", "5 saal", "20 saal"], "Sahih Bukhari 3902", ""),
    ("Wafat ke waqt Nabi ﷺ ki umar mubarak kitni thi?", "63 saal", ["60 saal", "65 saal", "70 saal"], "Sahih Bukhari 3536", ""),
    ("Hijrat mein Nabi ﷺ ke saathi kaun the?", "Abu Bakr (RA)", ["Umar (RA)", "Ali (RA)", "Usman (RA)"], "Surah At-Tawbah 9:40", ""),
    ("Hijrat mein Nabi ﷺ kis ghaar mein chhupe?", "Ghaar-e-Saur", ["Ghaar-e-Hira", "Ghaar-e-Uhud", "Ghaar-e-Kahf"], "Sahih Bukhari 3905", ""),
    ("Islam ki pehli badi jang kaunsi thi?", "Badr", ["Uhud", "Khandaq", "Hunain"], "Surah Aal-e-Imran 3:123", ""),
    ("Kis jang mein teerandaazon ke jagah chhorne se nuqsan hua?", "Uhud", ["Badr", "Khandaq", "Tabuk"], "Sahih Bukhari 3039", ""),
    ("Nabi ﷺ ki pehli zauja kaun thin?", "Khadijah (RA)", ["Aisha (RA)", "Hafsah (RA)", "Sawdah (RA)"], "Seerat-un-Nabi ﷺ", ""),
    ("Islam ke pehle muezzin kaun the?", "Bilal (RA)", ["Abu Bakr (RA)", "Ali (RA)", "Zaid (RA)"], "Abu Dawud 499", ""),
    ("Islam ke pehle khalifa kaun the?", "Abu Bakr (RA)", ["Umar (RA)", "Usman (RA)", "Ali (RA)"], "Khulafa-e-Rashideen", ""),
    ("Islam ke doosre khalifa kaun the?", "Umar (RA)", ["Abu Bakr (RA)", "Usman (RA)", "Ali (RA)"], "Khulafa-e-Rashideen", ""),
    ("Islam ke teesre khalifa kaun the?", "Usman (RA)", ["Ali (RA)", "Umar (RA)", "Abu Bakr (RA)"], "Khulafa-e-Rashideen", ""),
    ("Islam ke chauthe khalifa kaun the?", "Ali (RA)", ["Usman (RA)", "Hasan (RA)", "Umar (RA)"], "Khulafa-e-Rashideen", ""),
    ("Isra ki raat Nabi ﷺ Masjid-ul-Haram se kahan le jaye gaye?", "Masjid-ul-Aqsa", ["Masjid-e-Quba", "Masjid-e-Nabawi", "Taif"], "Surah Al-Isra 17:1", ""),
    ("Musalmanon ka pehla qibla kaunsa tha?", "Bait-ul-Maqdis", ["Kaaba", "Masjid-e-Quba", "Masjid-e-Nabawi"], "Sahih Bukhari 40", ""),
    ("Kis sahabi ko 'Saifullah' (Allah ki talwar) kaha gaya?", "Khalid bin Walid (RA)", ["Ali (RA)", "Hamzah (RA)", "Umar (RA)"], "Sahih Bukhari 3757", ""),
    ("Jannat ki auraton ki sardar kaun hain?", "Fatimah (RA)", ["Aisha (RA)", "Khadijah (RA)", "Aaminah"], "Sahih Bukhari 3624", ""),
    ("Islam ke arkaan kitne hain?", "Paanch", ["Teen", "Chaar", "Saat"], "Sahih Bukhari 8", ""),
    ("Qur'an kis mahine mein nazil hona shuru hua?", "Ramadan", ["Muharram", "Rajab", "Shawwal"], "Surah Al-Baqarah 2:185", ""),
    ("Laylat-ul-Qadr kitne mahino se behtar hai?", "Hazaar mahine", ["Sau mahine", "Saal bhar", "Das mahine"], "Surah Al-Qadr 97:3", ""),
    ("Zamzam ka chashma kin ke liye phoota?", "Hajar aur Ismail (AS)", ["Sarah aur Ishaq (AS)", "Maryam aur Isa (AS)", "Aaminah"], "Sahih Bukhari 3364", ""),
    ("Hijri calendar kis waqiye se shuru hota hai?", "Hijrat-e-Madinah", ["Wiladat-e-Nabi ﷺ", "Fath-e-Makkah", "Jang-e-Badr"], "Tareekh-e-Islam", ""),
    ("Fath-e-Makkah kis Hijri saal mein hui?", "8 Hijri", ["2 Hijri", "5 Hijri", "10 Hijri"], "Seerat-un-Nabi ﷺ", ""),
    ("Hajjat-ul-Wida kis Hijri saal mein hua?", "10 Hijri", ["8 Hijri", "6 Hijri", "11 Hijri"], "Seerat-un-Nabi ﷺ", ""),
    ("Sulah-e-Hudaibiyah kis Hijri saal mein hui?", "6 Hijri", ["2 Hijri", "8 Hijri", "9 Hijri"], "Seerat-un-Nabi ﷺ", ""),
    ("Jang-e-Badr kis Hijri saal mein hui?", "2 Hijri", ["3 Hijri", "5 Hijri", "1 Hijri"], "Seerat-un-Nabi ﷺ", ""),
    ("Kis sahabi ka laqab 'As-Siddiq' hai?", "Abu Bakr (RA)", ["Umar (RA)", "Usman (RA)", "Bilal (RA)"], "Sahih Bukhari 3675", ""),
    ("Kis sahabi ko 'Zun-Nurain' kaha jata hai?", "Usman (RA)", ["Ali (RA)", "Abu Bakr (RA)", "Talha (RA)"], "Do betiyon se nikah ki wajah se", ""),
    ("Nabi ﷺ ki kis beti ka nikah Ali (RA) se hua?", "Fatimah (RA)", ["Zainab (RA)", "Ruqayyah (RA)", "Umm Kulthum (RA)"], "Seerat-un-Nabi ﷺ", ""),
    ("Sab se zyada ahadees kis sahabi ne riwayat kin?", "Abu Hurairah (RA)", ["Abu Bakr (RA)", "Umar (RA)", "Salman Farsi (RA)"], "Kutub-e-Hadith", ""),
    ("Jang-e-Badr mein Musalman taqreeban kitne the?", "313", ["1000", "700", "3000"], "Sahih Bukhari 3959", ""),
    ("Nabi ﷺ ka bachpan mein doodh pilane wali daai ka naam?", "Halimah Sadiyah", ["Aaminah", "Umm Ayman", "Khadijah"], "Seerat-un-Nabi ﷺ", ""),
    ("Nabi ﷺ ki parwarish walida ke baad sab se pehle kis ne ki?", "Dada Abdul Muttalib", ["Chacha Abu Talib", "Chacha Hamzah", "Chacha Abbas"], "Seerat-un-Nabi ﷺ", ""),
    ("Nabi ﷺ ki wafat kis shehar mein hui?", "Madinah", ["Makkah", "Taif", "Khaibar"], "Seerat-un-Nabi ﷺ", ""),
]

TYPES = {
    'prophets': {'bank': PROPHETS, 'title': 'GUESS THE PROPHET', 'big': 'GUESS THE<br>PROPHET', 'bg': ['#13305e', '#0b1d3d', '#060e20'], 'short': 'Prophets Quiz',
                 'hooks': ["Anbiya ke qisse kitne yaad hain? 🌙\n8 sawal, har sawal ke liye 8 second.",
                           "Qur'an ke anbiya ka quiz! 📖\nNabi ka naam pehchano, 8 sawal.",
                           "Bachpan mein suni kahaniyan, kya ab bhi yaad hain? 🤲\nGuess the Prophet!"],
                 'tags': '#prophetsofislam #islamicquiz #quranstories #anbiya #zikartone #muslimreels #islamicreels #quran'},
    'duas': {'bank': DUAS, 'title': 'DUA QUIZ', 'big': 'DUA<br>QUIZ', 'bg': ['#5a1c2c', '#38101b', '#1a070c'], 'short': 'Dua Quiz',
             'hooks': ["Rozana ki duain kitni yaad hain? 🤲\n8 sawal, 8-8 second.",
                       "Yeh dua kab parhte hain? 🌙\nAaj ka Dua Quiz, imandari se!",
                       "Sunnat duain, chhoti chhoti, bari barkat wali ✨\nKitni pehchante ho?"],
             'tags': '#duas #masnoonduain #islamicquiz #sunnah #zikartone #muslimreels #islamicreels #dua'},
    'seerah': {'bank': SEERAH, 'title': 'SEERAH QUIZ', 'big': 'SEERAH<br>QUIZ', 'bg': ['#3b2463', '#24153f', '#100920'], 'short': 'Seerah Quiz',
               'hooks': ["Apne Nabi ﷺ ki seerat kitni jaante ho? 🌙\n8 sawal, 8-8 second.",
                         "Seerat-un-Nabi ﷺ aur Sahaba quiz 📖\nKitne sahi bata sakte ho?",
                         "Islami tareekh ka quiz ✨\nMakkah se Madinah tak, 8 sawal."],
               'tags': '#seerah #prophetmuhammad #sahaba #islamichistory #islamicquiz #zikartone #muslimreels #islamicreels'},
}

def verify():
    bad = 0
    for k, t in TYPES.items():
        for q, ans, wrong, ref, ar in t['bank']:
            opts = [ans] + wrong
            if len(set(opts)) != 4 or not ref or not q: bad += 1; print('BAD', k, q)
    return bad

def build(kind, used_from, n=8, seed=0):
    """8 questions for one reel. Walks the bank in a fixed shuffled order so a question only comes back
    after the whole bank has been used."""
    t = TYPES[kind]; bank = t['bank']
    order = list(range(len(bank))); random.Random('zk-' + kind).shuffle(order)
    rnd = random.Random(f'{kind}-{seed}')
    qs = []
    for j in range(n):
        q, ans, wrong, ref, ar = bank[order[(used_from + j) % len(order)]]
        opts = [ans] + list(wrong); rnd.shuffle(opts)
        qs.append({'kind': kind, 'q': q, 'ar': ar, 'opts': opts, 'ans': opts.index(ans), 'ref': ref})
    return qs

if __name__ == '__main__':
    print('bad', verify(), {k: len(v['bank']) for k, v in TYPES.items()})
