"""Rewrite the page copy in the organisers' voice, with the Durga Puja context.

Replaces the first-pass report wording (which read like a description of photographs)
with copy that places the visit inside Pratyabartan, Durga Puja 2026: the Puja prangan,
the integrated farm, and the Krishi Ratna League launched through this Puja.

Run once: python tools/copy_v2.py   (rewrites src/index.html in place)
Each key is the start of the old English line; values are (en, hi, bn), consumed in page order.
"""
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src" / "index.html"

NEW = {
    # ---- top of page
    "Skip to the report": [("Skip to content", "सामग्री पर जाएँ", "মূল অংশে যান")],
    "Munshir Bheri, Salt Lake Sector V · 17 and 18": [(
        "Durga Puja 2026 · Pratyabartan · Munshir Bheri, Salt Lake Sector V · 17 and 18 October",
        "दुर्गा पूजा 2026 · प्रत्यावर्तन · मुंशीर भेड़ी, साल्ट लेक सेक्टर पांच · 17 और 18 अक्टूबर",
        "দুর্গাপুজো ২০২৬ · প্রত্যাবর্তন · মুন্সির ভেড়ি, সল্টলেক সেক্টর ফাইভ · ১৭ ও ১৮ অক্টোবর")],
    "Dr Krishan Bir Chaudhary": [("Dr Krishan Bir Chaudhary", "प्रत्यावर्तन दुर्गा पूजा में", "প্রত্যাবর্তন দুর্গাপুজোয়")],
    "at the Pratyabartan Puja": [("at the Pratyabartan Durga Puja", "डॉ. कृष्ण बीर चौधरी", "ড. কৃষ্ণবীর চৌধুরী")],
    "The National President of Bharatiya Krishak Samaj was at": [(
        "The National President of Bharatiya Krishak Samaj came to Kolkata for Durga Puja 2026. On Shashthi and Saptami he was at the Puja prangan of Pratyabartan, Bengal’s first Durga Puja on the theme of farming, where a dump yard in the East Kolkata Wetlands has been turned into a living, integrated farm around Ma Durga’s pandal.",
        "भारतीय कृषक समाज के राष्ट्रीय अध्यक्ष दुर्गा पूजा 2026 के लिए कोलकाता आए। षष्ठी और सप्तमी को वे प्रत्यावर्तन के पूजा प्रांगण में रहे। यह बंगाल की पहली दुर्गा पूजा है जिसकी थीम खेती है, और यहाँ ईस्ट कोलकाता वेटलैंड्स का एक कूड़े का मैदान माँ दुर्गा के पंडाल के चारों ओर एक जीवंत, एकीकृत खेत में बदल दिया गया है।",
        "ভারতীয় কৃষক সমাজের জাতীয় সভাপতি দুর্গাপুজো ২০২৬-এ কলকাতায় এসেছিলেন। ষষ্ঠী ও সপ্তমীতে তিনি ছিলেন প্রত্যাবর্তনের পুজো প্রাঙ্গণে। এটি বাংলার প্রথম কৃষি-ভাবনার দুর্গাপুজো, যেখানে পূর্ব কলকাতা জলাভূমির একটি আবর্জনার স্তূপ মায়ের মণ্ডপ ঘিরে একটি জীবন্ত, সমন্বিত খামারে বদলে গেছে।")],
    "Dr Chaudhary seated at the morning sitting.": [
        ("Dr Krishan Bir Chaudhary in the Puja prangan on the morning of Saptami.",
         "सप्तमी की सुबह पूजा प्रांगण में डॉ. कृष्ण बीर चौधरी।",
         "সপ্তমীর সকালে পুজো প্রাঙ্গণে ড. কৃষ্ণবীর চৌধুরী।"),
        ("Dr Chaudhary at the Saptami morning sitting.",
         "सप्तमी की सुबह की बैठक में डॉ. चौधरी।",
         "সপ্তমীর সকালের বৈঠকে ড. চৌধুরী।"),
    ],
    "dates": [("days at the Puja", "दिन पूजा में", "দিন পুজোয়")],

    # ---- poster and opening
    "The Puja poster.": [(
        "Pratyabartan, Durga Puja 2026: শিকড়, সম্ভাবনা, সমৃদ্ধি, roots, possibility, prosperity. Jointly organised by KarmYog for the 21st Century and Bharatiya Krishak Samaj.",
        "प्रत्यावर्तन, दुर्गा पूजा 2026: শিকড়, সম্ভাবনা, সমৃদ্ধি, यानी जड़ें, संभावना, समृद्धि। KarmYog for the 21st Century और भारतीय कृषक समाज का संयुक्त आयोजन।",
        "প্রত্যাবর্তন, দুর্গাপুজো ২০২৬: শিকড়, সম্ভাবনা, সমৃদ্ধি। KarmYog for the 21st Century ও ভারতীয় কৃষক সমাজের যৌথ আয়োজন।")],
    "Dr Krishan Bir Chaudhary came to Kolkata for this Puja.": [(
        "Pratyabartan means return. This Puja returns Durga Puja to the harvest it was always timed to: Ma Durga arrives with the Nabapatrika, the nine plants, and the festival has always belonged to the farming year. Durga Puja 2026 puts soil, seed, water and the farming family at the centre of the pandal.",
        "प्रत्यावर्तन का अर्थ है लौटना। यह पूजा दुर्गा पूजा को उसी फ़सल की ओर लौटाती है जिससे यह पर्व हमेशा जुड़ा रहा है: माँ दुर्गा नवपत्रिका, यानी नौ पौधों के साथ आती हैं, और यह उत्सव सदा खेती के वर्ष का हिस्सा रहा है। दुर्गा पूजा 2026 मिट्टी, बीज, पानी और किसान परिवार को पंडाल के केंद्र में रखती है।",
        "প্রত্যাবর্তন মানে ফিরে আসা। এই পুজো দুর্গাপুজোকে ফিরিয়ে আনে সেই ফসলের কাছে, যার সঙ্গে উৎসবটি চিরকাল বাঁধা: মা দুর্গা আসেন নবপত্রিকা, অর্থাৎ ন’টি গাছ সঙ্গে নিয়ে, আর এই উৎসব বরাবর চাষের বছরেরই অংশ। দুর্গাপুজো ২০২৬ মাটি, বীজ, জল আর কৃষক পরিবারকে মণ্ডপের কেন্দ্রে রেখেছে।")],
    "The account of the land is the organisers": [(
        "The Puja prangan stands on an island in the East Kolkata Wetlands at Munshir Bheri, Salt Lake Sector V. In forty-five days the ground went from a dump yard to an integrated farm, where crops, a lotus pond, fish, animals and trees each feed the next, set around Mayer Bari, the pandal of Ma Durga. It is a biophilic Durga Puja: the worship and the living farm are one experience, and the farm is a model for village farms across Bengal.",
        "पूजा प्रांगण मुंशीर भेड़ी, साल्ट लेक सेक्टर पांच में ईस्ट कोलकाता वेटलैंड्स के एक टापू पर है। पैंतालीस दिनों में यह ज़मीन कूड़े के मैदान से एक एकीकृत खेत बन गई, जहाँ फ़सलें, कमल का तालाब, मछलियाँ, पशु और पेड़ एक-दूसरे को पोषण देते हैं, और इनके बीच है मायेर बाड़ी, माँ दुर्गा का पंडाल। यह एक बायोफ़िलिक दुर्गा पूजा है: पूजा और जीवंत खेत एक ही अनुभव हैं, और यही खेत पूरे बंगाल के गाँवों के खेतों का आदर्श है।",
        "পুজো প্রাঙ্গণ মুন্সির ভেড়িতে, সল্টলেক সেক্টর ফাইভে, পূর্ব কলকাতা জলাভূমির একটি দ্বীপে। পঁয়তাল্লিশ দিনে এই জমি আবর্জনার স্তূপ থেকে হয়ে উঠেছে সমন্বিত খামার, যেখানে ফসল, পদ্মপুকুর, মাছ, পশু আর গাছ একে অন্যকে পুষ্টি জোগায়, আর তার মাঝখানে মায়ের বাড়ি, মা দুর্গার মণ্ডপ। এ এক বায়োফিলিক দুর্গাপুজো: পুজো আর জীবন্ত খামার একই অভিজ্ঞতা, আর এই খামারই সারা বাংলার গ্রামের খামারের আদর্শ।")],

    "Durga at Munshir Bheri, Mahishasuramardini": [(
        "Ma Durga at the Pratyabartan Puja, Mahishasuramardini, with Ganesh, Lakshmi, Saraswati and Kartik, at the heart of the Puja prangan.",
        "प्रत्यावर्तन पूजा में माँ दुर्गा, महिषासुरमर्दिनी, साथ में गणेश, लक्ष्मी, सरस्वती और कार्तिक, पूजा प्रांगण के केंद्र में।",
        "প্রত্যাবর্তন পুজোয় মা দুর্গা, মহিষাসুরমর্দিনী, সঙ্গে গণেশ, লক্ষ্মী, সরস্বতী ও কার্তিক, পুজো প্রাঙ্গণের কেন্দ্রে।")],

    # ---- 17 October, Shashthi evening
    "17 October, evening": [("17 October, Shashthi evening", "17 अक्टूबर, षष्ठी की शाम", "১৭ অক্টোবর, ষষ্ঠীর সন্ধ্যা")],
    "The evening began at the table.": [(
        "On Shashthi evening, the day the Goddess is welcomed, Dr Chaudhary sat down to dinner at the Puja ground with Shri Dilip Ghosh, Minister for Panchayati Raj, Rural Development and Agricultural Marketing, and Olivier Jager, Chairman of ForwardKeys, who had come with his family. Mahacharya Sourabh J. Sarkar, State President of Bharatiya Krishak Samaj in West Bengal, hosted the table in the yellow of KarmYog.",
        "षष्ठी की शाम, जिस दिन देवी का बोधन होता है, डॉ. चौधरी ने पूजा स्थल पर पंचायती राज, ग्रामीण विकास और कृषि विपणन मंत्री श्री दिलीप घोष और ForwardKeys के चेयरमैन Olivier Jager के साथ रात्रिभोज किया। Olivier Jager अपने परिवार के साथ आए थे। पश्चिम बंगाल में भारतीय कृषक समाज के प्रदेश अध्यक्ष महाचार्य सौरभ जे. सरकार ने KarmYog के पीले रंग में मेज़बानी की।",
        "ষষ্ঠীর সন্ধ্যায়, দেবীর বোধনের দিনে, ড. চৌধুরী পুজো প্রাঙ্গণে নৈশভোজে বসেন পঞ্চায়েতি রাজ, গ্রামোন্নয়ন ও কৃষি বিপণন মন্ত্রী শ্রী দিলীপ ঘোষ এবং ForwardKeys-এর চেয়ারম্যান Olivier Jager-এর সঙ্গে। Olivier Jager এসেছিলেন সপরিবারে। পশ্চিমবঙ্গে ভারতীয় কৃষক সমাজের রাজ্য সভাপতি মহাচার্য শৌরভ জে. সরকার KarmYog-এর হলুদ পোশাকে আতিথ্য দেন।")],
    "The first sitting, on the evening of 17 October.": [(
        "Dinner on Shashthi: Olivier Jager, Shri Dilip Ghosh and Dr Chaudhary, with Mahacharya Sarkar.",
        "षष्ठी का रात्रिभोज: Olivier Jager, श्री दिलीप घोष और डॉ. चौधरी, साथ में महाचार्य सरकार।",
        "ষষ্ঠীর নৈশভোজ: Olivier Jager, শ্রী দিলীপ ঘোষ ও ড. চৌধুরী, সঙ্গে মহাচার্য সরকার।")],
    "Dr Chaudhary and Mahacharya Sarkar, a portrait": [(
        "Dr Chaudhary and Mahacharya Sarkar on the Puja ground.",
        "पूजा स्थल पर डॉ. चौधरी और महाचार्य सरकार।",
        "পুজো প্রাঙ্গণে ড. চৌধুরী ও মহাচার্য সরকার।")],
    "Dr Chaudhary with Olivier Jager.": [(
        "Dr Chaudhary in conversation with Olivier Jager.",
        "Olivier Jager से बातचीत करते डॉ. चौधरी।",
        "Olivier Jager-এর সঙ্গে কথায় ড. চৌধুরী।")],
    "Mahacharya Sarkar, Dr Chaudhary and Olivier Jager.": [(
        "Mahacharya Sarkar welcomes Dr Chaudhary and Olivier Jager under the lights of the prangan.",
        "प्रांगण की रोशनी में महाचार्य सरकार डॉ. चौधरी और Olivier Jager का स्वागत करते हुए।",
        "প্রাঙ্গণের আলোয় ড. চৌধুরী ও Olivier Jager-কে স্বাগত জানাচ্ছেন মহাচার্য সরকার।")],

    # ---- 17 October, darshan
    "17 October, night": [("17 October, darshan", "17 अक्टूबर, दर्शन", "১৭ অক্টোবর, দর্শন")],
    "From the table the party went to the puja prangan.": [(
        "From the table the guests walked into the Puja prangan. Dr Chaudhary was welcomed in the Bengali way, with a lamp and a conch, and Mahacharya Sarkar led the party along the lit bamboo walkways over the water. At 10.33 p.m. they stood before Ma Durga. Dr Chaudhary offered his pranam with joined hands, Olivier Jager and his family beside him, and the lights of Sector V glowed behind the pandal.",
        "मेज़ से उठकर अतिथि पूजा प्रांगण में आए। डॉ. चौधरी का बंगाली रीति से, दीप और शंख के साथ स्वागत हुआ, और महाचार्य सरकार उन्हें पानी के ऊपर बने रोशन बाँस के रास्तों से ले चले। रात 10.33 बजे वे माँ दुर्गा के सामने खड़े थे। डॉ. चौधरी ने हाथ जोड़कर प्रणाम किया, साथ में Olivier Jager और उनका परिवार थे, और पंडाल के पीछे सेक्टर पांच की रोशनियाँ जगमगा रही थीं।",
        "টেবিল থেকে অতিথিরা পুজো প্রাঙ্গণে এলেন। প্রদীপ আর শাঁখ দিয়ে বাঙালি রীতিতে ড. চৌধুরীকে বরণ করা হয়, আর মহাচার্য সরকার জলের ওপর আলো-ঝলমল বাঁশের পথ ধরে সবাইকে নিয়ে যান। রাত ১০টা ৩৩-এ তাঁরা মা দুর্গার সামনে দাঁড়ান। হাত জোড় করে প্রণাম জানান ড. চৌধুরী, পাশে Olivier Jager ও তাঁর পরিবার, আর মণ্ডপের পিছনে জ্বলছিল সেক্টর ফাইভের আলো।")],
    "Reception at the prangan, after dinner": [(
        "Dr Chaudhary is welcomed to the Puja prangan with a lamp.",
        "दीप के साथ पूजा प्रांगण में डॉ. चौधरी का स्वागत।",
        "প্রদীপ দিয়ে পুজো প্রাঙ্গণে ড. চৌধুরীকে বরণ।")],
    "Mahacharya Sarkar greets Dr Chaudhary.": [(
        "Mahacharya Sarkar greets Dr Chaudhary, Olivier Jager beside them.",
        "महाचार्य सरकार डॉ. चौधरी का अभिनंदन करते हुए, पास में Olivier Jager।",
        "ড. চৌধুরীকে অভিনন্দন জানাচ্ছেন মহাচার্য সরকার, পাশে Olivier Jager।")],
    "Dr Chaudhary, Mahacharya Sarkar and Olivier Jager.": [(
        "Under the bamboo canopy: Dr Chaudhary, Mahacharya Sarkar and Olivier Jager.",
        "बाँस की छतरी के नीचे: डॉ. चौधरी, महाचार्य सरकार और Olivier Jager।",
        "বাঁশের চাঁদোয়ার নিচে: ড. চৌধুরী, মহাচার্য সরকার ও Olivier Jager।")],
    "The party along the railing": [(
        "Walking the lit prangan on Shashthi night.",
        "षष्ठी की रात रोशन प्रांगण में।",
        "ষষ্ঠীর রাতে আলোকিত প্রাঙ্গণে।")],
    "On the walkway, before the darshan.": [(
        "Along the walkway towards Mayer Bari.",
        "मायेर बाड़ी की ओर जाते रास्ते पर।",
        "মায়ের বাড়ির পথে।")],
    "Olivier Jager is greeted with members of his family.": [(
        "Olivier Jager and his family are welcomed to the Puja.",
        "Olivier Jager और उनके परिवार का पूजा में स्वागत।",
        "পুজোয় Olivier Jager ও তাঁর পরিবারকে স্বাগত।")],
    "10.33 p.m. Before Durga.": [(
        "10.33 p.m. Before Ma Durga: Dr Chaudhary with joined hands, Mahacharya Sarkar, and Olivier Jager with his family.",
        "रात 10.33। माँ दुर्गा के सामने: हाथ जोड़े डॉ. चौधरी, महाचार्य सरकार, और Olivier Jager अपने परिवार के साथ।",
        "রাত ১০টা ৩৩। মা দুর্গার সামনে: হাত জোড় করে ড. চৌধুরী, মহাচার্য সরকার, আর সপরিবারে Olivier Jager।")],

    # ---- 18 October, Saptami morning
    "18 October, morning": [("18 October, Saptami morning", "18 अक्टूबर, सप्तमी की सुबह", "১৮ অক্টোবর, সপ্তমীর সকাল")],
    "The morning sitting is on the clock from 10.43.": [(
        "Saptami, the day of the Nabapatrika, began for Dr Chaudhary with a sitting in the Puja prangan at 10.43 a.m., under a bamboo canopy with the wetland and the towers of Sector V open behind. Shri Dilip Ghosh, in a white kurta and a tricolour stole, spoke with the circle, while a screen beside them carried the Krishi Ratna League, the year-long league for the farmers of Bengal that begins at this Puja.",
        "सप्तमी, नवपत्रिका के दिन, डॉ. चौधरी की सुबह 10.43 बजे पूजा प्रांगण में एक बैठक से शुरू हुई, बाँस की छतरी के नीचे, पीछे खुली जलाभूमि और सेक्टर पांच की इमारतें। सफेद कुर्ते और तिरंगे स्टोल में श्री दिलीप घोष ने सबसे बात की, और पास की स्क्रीन पर कृषि रत्न लीग थी, बंगाल के किसानों के लिए साल भर चलने वाली लीग, जो इसी पूजा से शुरू होती है।",
        "সপ্তমী, নবপত্রিকার দিন, ড. চৌধুরীর সকাল শুরু হল সকাল ১০টা ৪৩-এ পুজো প্রাঙ্গণে এক বৈঠকে, বাঁশের চাঁদোয়ার নিচে, পিছনে খোলা জলাভূমি আর সেক্টর ফাইভের বাড়ি। সাদা কুর্তা আর তেরঙ্গা উত্তরীয়তে শ্রী দিলীপ ঘোষ সবার সঙ্গে কথা বলেন, আর পাশের পর্দায় ছিল কৃষি রত্ন লীগ, বাংলার কৃষকদের জন্য সারা বছরের লীগ, যার শুরু এই পুজো থেকেই।")],
    "10.43 a.m., stamped Kolkata.": [(
        "The Krishi Ratna League on screen at the morning sitting, with Shri Dilip Ghosh and Mahacharya Sarkar.",
        "सुबह की बैठक में स्क्रीन पर कृषि रत्न लीग, साथ में श्री दिलीप घोष और महाचार्य सरकार।",
        "সকালের বৈঠকে পর্দায় কৃষি রত্ন লীগ, সঙ্গে শ্রী দিলীপ ঘোষ ও মহাচার্য সরকার।")],
    "By the screen. A portrait": [(
        "Beside the League screen, by the wetland.",
        "जलाभूमि के किनारे, लीग की स्क्रीन के पास।",
        "জলাভূমির ধারে, লীগের পর্দার পাশে।")],
    "Shri Dilip Ghosh speaking at the morning sitting.": [(
        "Shri Dilip Ghosh speaks at the morning sitting.",
        "सुबह की बैठक में बोलते श्री दिलीप घोष।",
        "সকালের বৈঠকে বলছেন শ্রী দিলীপ ঘোষ।")],
    "10.44 a.m. Shri Dilip Ghosh, phone in hand": [(
        "Shri Dilip Ghosh and Mahacharya Sarkar beside the Krishi Ratna League screen.",
        "कृषि रत्न लीग की स्क्रीन के पास श्री दिलीप घोष और महाचार्य सरकार।",
        "কৃষি রত্ন লীগের পর্দার পাশে শ্রী দিলীপ ঘোষ ও মহাচার্য সরকার।")],
    "Mahacharya Sarkar at the morning sitting. A portrait.": [(
        "Mahacharya Sourabh J. Sarkar, host of the Puja.",
        "पूजा के मेज़बान महाचार्य सौरभ जे. सरकार।",
        "পুজোর আয়োজক মহাচার্য শৌরভ জে. সরকার।")],
    "10.45 a.m. The morning sitting in the round.": [(
        "The morning sitting in the round, the wetland behind.",
        "पूरी बैठक एक घेरे में, पीछे जलाभूमि।",
        "পুরো বৈঠক এক বৃত্তে, পিছনে জলাভূমি।")],

    # ---- 18 October, with the press
    "18 October, the press": [("18 October, with the press", "18 अक्टूबर, मीडिया के साथ", "১৮ অক্টোবর, সংবাদমাধ্যমের সঙ্গে")],
    "By 12.13 p.m. Krishi Barta was under": [(
        "By midday the Puja prangan had become a story. At 12.13 p.m. Krishi Barta, the Bangla agriculture channel, recorded with Dr Chaudhary and Shri Dilip Ghosh under the প্রত্যাবর্তন banner. At 12.25 p.m. Deeksha Kohli, anchor and journalist with Sansad TV, spoke with Shri Dilip Ghosh among the clay pots of the farm.",
        "दोपहर तक पूजा प्रांगण ख़बर बन चुका था। दोपहर 12.13 बजे बांग्ला कृषि चैनल कृषिवार्ता ने প্রত্যাবর্তন के बैनर के नीचे डॉ. चौधरी और श्री दिलीप घोष के साथ रिकॉर्डिंग की। 12.25 बजे संसद टीवी की एंकर और पत्रकार दीक्षा कोहली ने खेत के मिट्टी के घड़ों के बीच श्री दिलीप घोष से बात की।",
        "দুপুরের মধ্যেই পুজো প্রাঙ্গণ খবর হয়ে উঠেছিল। দুপুর ১২টা ১৩-য় বাংলা কৃষি চ্যানেল কৃষিবার্তা প্রত্যাবর্তন ব্যানারের নিচে ড. চৌধুরী ও শ্রী দিলীপ ঘোষের সঙ্গে রেকর্ডিং করে। ১২টা ২৫-এ সংসদ টিভির অ্যাঙ্কর ও সাংবাদিক দীক্ষা কোহলি খামারের মাটির হাঁড়ির মাঝে শ্রী দিলীপ ঘোষের সঙ্গে কথা বলেন।")],
    "Smt Rinku Majumder Ghosh, Adhyaksha of the Mahila Mandal of Bharatiya Krishak Samaj, spoke": [(
        "Smt Rinku Majumder Ghosh, Adhyaksha of the Mahila Mandal of Bharatiya Krishak Samaj, also sat with Krishi Barta to speak about the Puja and its farm.",
        "भारतीय कृषक समाज के महिला मंडल की अध्यक्षा श्रीमती रिंकू मजुमदार घोष ने भी कृषिवार्ता से पूजा और उसके खेत के बारे में बात की।",
        "ভারতীয় কৃষক সমাজের মহিলা মণ্ডলের অধ্যক্ষা শ্রীমতী রিঙ্কু মজুমদার ঘোষও কৃষিবার্তার সঙ্গে পুজো আর তার খামার নিয়ে কথা বলেন।")],
    "12.13 p.m. Krishi Barta under the": [(
        "12.13 p.m. Krishi Barta with Dr Chaudhary and Shri Dilip Ghosh under the প্রত্যাবর্তন banner.",
        "दोपहर 12.13। প্রত্যাবর্তন के बैनर के नीचे डॉ. चौधरी और श्री दिलीप घोष के साथ कृषिवार्ता।",
        "দুপুর ১২টা ১৩। প্রত্যাবর্তন ব্যানারের নিচে ড. চৌধুরী ও শ্রী দিলীপ ঘোষের সঙ্গে কৃষিবার্তা।")],
    "12.13 p.m. Krishi Barta with Shri Dilip Ghosh.": [(
        "Shri Dilip Ghosh speaks to Krishi Barta.",
        "कृषिवार्ता से बात करते श्री दिलीप घोष।",
        "কৃষিবার্তার সঙ্গে কথা বলছেন শ্রী দিলীপ ঘোষ।")],
    "12.13 p.m. The group during": [(
        "The Samaj gathers around the Krishi Barta recording.",
        "कृषिवार्ता की रिकॉर्डिंग के इर्द-गिर्द समाज के लोग।",
        "কৃষিবার্তার রেকর্ডিং ঘিরে সমাজের সদস্যরা।")],
    "12.25 p.m. Deeksha Kohli of Sansad TV": [(
        "12.25 p.m. Deeksha Kohli of Sansad TV with Shri Dilip Ghosh among the clay pots of the farm.",
        "दोपहर 12.25। खेत के मिट्टी के घड़ों के बीच संसद टीवी की दीक्षा कोहली, श्री दिलीप घोष के साथ।",
        "দুপুর ১২টা ২৫। খামারের মাটির হাঁড়ির মাঝে সংসদ টিভির দীক্ষা কোহলি, শ্রী দিলীপ ঘোষের সঙ্গে।")],
    "Shri Dilip Ghosh speaking beside the clay pots.": [(
        "Shri Dilip Ghosh on the farm path by the water.",
        "पानी के किनारे खेत की पगडंडी पर श्री दिलीप घोष।",
        "জলের ধারে খামারের পথে শ্রী দিলীপ ঘোষ।")],
    "Shri Dilip Ghosh. A portrait from the press round.": [(
        "Shri Dilip Ghosh, Minister for Panchayati Raj, Rural Development and Agricultural Marketing.",
        "पंचायती राज, ग्रामीण विकास और कृषि विपणन मंत्री श्री दिलीप घोष।",
        "পঞ্চায়েতি রাজ, গ্রামোন্নয়ন ও কৃষি বিপণন মন্ত্রী শ্রী দিলীপ ঘোষ।")],
    "Deeksha Kohli with the minister. Twelve seconds.": [(
        "Deeksha Kohli of Sansad TV with Shri Dilip Ghosh.",
        "संसद टीवी की दीक्षा कोहली, श्री दिलीप घोष के साथ।",
        "সংসদ টিভির দীক্ষা কোহলি, শ্রী দিলীপ ঘোষের সঙ্গে।")],
    "Krishi Barta with Shri Dilip Ghosh. Twenty-one seconds.": [(
        "Krishi Barta interviews Shri Dilip Ghosh.",
        "कृषिवार्ता को साक्षात्कार देते श्री दिलीप घोष।",
        "কৃষিবার্তাকে সাক্ষাৎকার দিচ্ছেন শ্রী দিলীপ ঘোষ।")],

    # ---- 18 October, on the farm
    "18 October, the welcome": [("18 October, on the farm", "18 अक्टूबर, खेत पर", "১৮ অক্টোবর, খামারে")],
    "At 12.45 p.m. Dr Chaudhary was welcomed on the farm.": [(
        "At 12.45 p.m. Dr Chaudhary was welcomed onto the integrated farm, with Mahacharya Sarkar at his side. He walked the paths between the beds, the bamboo trellises, the hanging clay pots and the green-roofed huts, through ground that only weeks earlier had been a dump yard.",
        "दोपहर 12.45 बजे डॉ. चौधरी का एकीकृत खेत पर स्वागत हुआ, साथ में महाचार्य सरकार थे। वे क्यारियों, बाँस के मचानों, टँगे मिट्टी के घड़ों और हरी छत वाली झोंपड़ियों के बीच के रास्तों पर चले, उस ज़मीन पर जो कुछ ही हफ़्ते पहले कूड़े का मैदान थी।",
        "দুপুর ১২টা ৪৫-এ সমন্বিত খামারে ড. চৌধুরীকে বরণ করা হয়, পাশে মহাচার্য সরকার। তিনি হাঁটলেন বেড, বাঁশের মাচা, ঝুলন্ত মাটির হাঁড়ি আর সবুজ ছাউনির কুঁড়েঘরের মাঝের পথ ধরে, সেই জমিতে, যা কয়েক সপ্তাহ আগেও ছিল আবর্জনার স্তূপ।")],
    "The road into Munshir Bheri, the minister stepping out": [(
        "The road to the Puja runs along the wetland from Sector V to Munshir Bheri. The arrival of Shri Dilip Ghosh, the walk in and the welcome line are in the films below.",
        "पूजा तक का रास्ता सेक्टर पांच से मुंशीर भेड़ी तक जलाभूमि के किनारे चलता है। श्री दिलीप घोष का आगमन, अंदर तक की चाल और स्वागत की पंक्ति नीचे की फ़िल्मों में है।",
        "পুজোর পথ সেক্টর ফাইভ থেকে মুন্সির ভেড়ি পর্যন্ত চলে জলাভূমির ধার দিয়ে। শ্রী দিলীপ ঘোষের আগমন, ভিতরে আসা আর অভ্যর্থনার সারি নিচের ভিডিওতে।")],
    "12.45 p.m. Dr Krishan Bir Chaudhary is received": [(
        "12.45 p.m. Dr Krishan Bir Chaudhary is welcomed onto the farm, Mahacharya Sarkar beside him.",
        "दोपहर 12.45। डॉ. कृष्ण बीर चौधरी का खेत पर स्वागत, पास में महाचार्य सरकार।",
        "দুপুর ১২টা ৪৫। খামারে ড. কৃষ্ণবীর চৌধুরীকে বরণ, পাশে মহাচার্য সরকার।")],
    "On the farm. Mahacharya Sarkar, Dr Chaudhary, and reporters.": [(
        "On the integrated farm: Mahacharya Sarkar and Dr Chaudhary with Krishi Barta.",
        "एकीकृत खेत पर: महाचार्य सरकार और डॉ. चौधरी, साथ में कृषिवार्ता।",
        "সমন্বিত খামারে: মহাচার্য সরকার ও ড. চৌধুরী, সঙ্গে কৃষিবার্তা।")],
    "The wetland road into Munshir Bheri.": [(
        "The road to the Puja along the wetland.",
        "जलाभूमि के किनारे पूजा तक का रास्ता।",
        "জলাভূমির ধার দিয়ে পুজোর পথ।")],
    "Shri Dilip Ghosh steps out, police beside the car.": [(
        "Shri Dilip Ghosh arrives at the Puja.",
        "पूजा में श्री दिलीप घोष का आगमन।",
        "পুজোয় শ্রী দিলীপ ঘোষের আগমন।")],
    "The walk in, with police.": [(
        "The walk in to the Puja prangan.",
        "पूजा प्रांगण की ओर।",
        "পুজো প্রাঙ্গণের পথে।")],
    "The reception line.": [(
        "The welcome line at the prangan.",
        "प्रांगण में स्वागत की पंक्ति।",
        "প্রাঙ্গণে অভ্যর্থনার সারি।")],
    "At 12.50 p.m. Krishi Barta was with Dr Chaudhary on the farm.": [(
        "At 12.50 p.m. Dr Chaudhary spoke to Krishi Barta on the farm, the towers of Salt Lake rising beyond the wetland.",
        "दोपहर 12.50 बजे डॉ. चौधरी ने खेत पर कृषिवार्ता से बात की, जलाभूमि के उस पार साल्ट लेक की इमारतें दिख रही थीं।",
        "দুপুর ১২টা ৫০-এ খামারে কৃষিবার্তার সঙ্গে কথা বলেন ড. চৌধুরী, জলাভূমির ওপারে সল্টলেকের উঁচু বাড়ি।")],
    "12.50 p.m. Krishi Barta with Dr Chaudhary on the farm.": [(
        "12.50 p.m. Dr Chaudhary speaks to Krishi Barta on the farm.",
        "दोपहर 12.50। खेत पर कृषिवार्ता से बात करते डॉ. चौधरी।",
        "দুপুর ১২টা ৫০। খামারে কৃষিবার্তার সঙ্গে ড. চৌধুরী।")],
    "12.50 p.m. The same conversation, a wider frame.": [(
        "The interview among the beds and huts of the farm.",
        "खेत की क्यारियों और झोंपड़ियों के बीच साक्षात्कार।",
        "খামারের বেড আর কুঁড়েঘরের মাঝে সাক্ষাৎকার।")],
    "Krishi Barta with Dr Chaudhary. Twelve seconds.": [(
        "Dr Chaudhary with Krishi Barta.",
        "कृषिवार्ता के साथ डॉ. चौधरी।",
        "কৃষিবার্তার সঙ্গে ড. চৌধুরী।")],

    # ---- 18 October, in the Puja prangan
    "18 October, in the pavilion": [("18 October, in the Puja prangan", "18 अक्टूबर, पूजा प्रांगण में", "১৮ অক্টোবর, পুজো প্রাঙ্গণে")],
    "In the pavilion Shri Dilip Ghosh held a tablet": [(
        "In the Puja prangan, under the bamboo and lattice canopy beside Mayer Bari, the Krishi Ratna League anthem film was unveiled. Shri Dilip Ghosh held the tablet and the microphone as the film played, Dr Chaudhary watching from the next seat and Smt Rinku Majumder Ghosh on the minister’s other side. The League, launched through this Puja, celebrates agricultural excellence across Bengal through fifteen zonal teams.",
        "मायेर बाड़ी के पास, पूजा प्रांगण में बाँस और जाली की छतरी के नीचे, कृषि रत्न लीग की गान-फ़िल्म का अनावरण हुआ। फ़िल्म चलते समय श्री दिलीप घोष ने टैबलेट और माइक्रोफोन थामे रखा, बगल की सीट से डॉ. चौधरी देख रहे थे और मंत्री के दूसरी ओर श्रीमती रिंकू मजुमदार घोष बैठी थीं। इसी पूजा से शुरू हुई यह लीग पंद्रह ज़ोनल टीमों के साथ पूरे बंगाल में खेती की उत्कृष्टता का उत्सव मनाती है।",
        "মায়ের বাড়ির পাশে, পুজো প্রাঙ্গণে বাঁশ আর জালির চাঁদোয়ার নিচে উন্মোচিত হল কৃষি রত্ন লীগের সঙ্গীত-চলচ্চিত্র। ছবি চলার সময় শ্রী দিলীপ ঘোষের হাতে ছিল ট্যাবলেট আর মাইক্রোফোন, পাশের আসন থেকে দেখছিলেন ড. চৌধুরী, আর মন্ত্রীর অন্য পাশে শ্রীমতী রিঙ্কু মজুমদার ঘোষ। এই পুজো থেকে শুরু হওয়া লীগ পনেরোটি জোনাল দল নিয়ে সারা বাংলায় কৃষির উৎকর্ষ উদযাপন করে।")],
    "Shri Dilip Ghosh holds the tablet and a microphone.": [(
        "The unveiling of the Krishi Ratna League anthem film: Shri Dilip Ghosh with the tablet, Dr Chaudhary and Smt Rinku Majumder Ghosh beside him.",
        "कृषि रत्न लीग की गान-फ़िल्म का अनावरण: टैबलेट के साथ श्री दिलीप घोष, पास में डॉ. चौधरी और श्रीमती रिंकू मजुमदार घोष।",
        "কৃষি রত্ন লীগের সঙ্গীত-চলচ্চিত্রের উন্মোচন: ট্যাবলেট হাতে শ্রী দিলীপ ঘোষ, পাশে ড. চৌধুরী ও শ্রীমতী রিঙ্কু মজুমদার ঘোষ।")],
    "Mahacharya Sarkar read from a sheet into a microphone.": [(
        "In the same sitting, in the presence of the National President, Mahacharya Sarkar read out the names of nine members inducted to the state committee of Bharatiya Krishak Samaj, West Bengal. Dr Swapan Chakraborty was appointed to the Central Advisory Committee; his letter of 18 October 2026 is signed by the State President.",
        "इसी बैठक में, राष्ट्रीय अध्यक्ष की उपस्थिति में, महाचार्य सरकार ने भारतीय कृषक समाज, पश्चिम बंगाल की राज्य समिति में शामिल नौ सदस्यों के नाम पढ़े। डॉ. स्वपन चक्रवर्ती को केंद्रीय सलाहकार समिति में नियुक्त किया गया; 18 अक्टूबर 2026 का उनका पत्र प्रदेश अध्यक्ष द्वारा हस्ताक्षरित है।",
        "সেই বৈঠকেই, জাতীয় সভাপতির উপস্থিতিতে, মহাচার্য সরকার ভারতীয় কৃষক সমাজ, পশ্চিমবঙ্গের রাজ্য কমিটিতে অন্তর্ভুক্ত ন’জন সদস্যের নাম পড়ে শোনান। ড. স্বপন চক্রবর্তী নিযুক্ত হন কেন্দ্রীয় উপদেষ্টা কমিটিতে; ১৮ অক্টোবর ২০২৬-এর তাঁর নিয়োগপত্রে রাজ্য সভাপতির স্বাক্ষর।")],
    "The appointment letter of 18 October 2026": [(
        "Dr Swapan Chakraborty’s letter of appointment to the Central Advisory Committee of Bharatiya Krishak Samaj, West Bengal, 18 October 2026.",
        "भारतीय कृषक समाज, पश्चिम बंगाल की केंद्रीय सलाहकार समिति में डॉ. स्वपन चक्रवर्ती का नियुक्ति पत्र, 18 अक्टूबर 2026।",
        "ভারতীয় কৃষক সমাজ, পশ্চিমবঙ্গের কেন্দ্রীয় উপদেষ্টা কমিটিতে ড. স্বপন চক্রবর্তীর নিয়োগপত্র, ১৮ অক্টোবর ২০২৬।")],
    "The sabha sat under the bamboo roof.": [(
        "Through the afternoon the prangan was full: the wetland open on one side, Ma Durga at the far end of the canopy, and members of the Samaj, farmers and guests gathered around the National President.",
        "पूरी दोपहर प्रांगण भरा रहा: एक ओर खुली जलाभूमि, छतरी के दूसरे छोर पर माँ दुर्गा, और राष्ट्रीय अध्यक्ष के चारों ओर समाज के सदस्य, किसान और अतिथि।",
        "সারা দুপুর প্রাঙ্গণ ছিল ভরা: এক দিকে খোলা জলাভূমি, চাঁদোয়ার অন্য প্রান্তে মা দুর্গা, আর জাতীয় সভাপতিকে ঘিরে সমাজের সদস্য, কৃষক ও অতিথিরা।")],
    "Dr Krishan Bir Chaudhary in the pavilion.": [(
        "Dr Krishan Bir Chaudhary in the Puja prangan.",
        "पूजा प्रांगण में डॉ. कृष्ण बीर चौधरी।",
        "পুজো প্রাঙ্গণে ড. কৃষ্ণবীর চৌধুরী।")],
    "The minister with the tablet, Smt Rinku": [(
        "The Krishi Ratna League anthem film plays for the first time.",
        "कृषि रत्न लीग की गान-फ़िल्म पहली बार।",
        "প্রথমবার কৃষি রত্ন লীগের সঙ্গীত-চলচ্চিত্র।")],
    "The sabha. Durga at the left of the pavilion": [(
        "The sabha in the Puja prangan, Ma Durga at the far end, the wetland open behind.",
        "पूजा प्रांगण में सभा, दूर छोर पर माँ दुर्गा, पीछे खुली जलाभूमि।",
        "পুজো প্রাঙ্গণে সভা, দূরে মা দুর্গা, পিছনে খোলা জলাভূমি।")],
    "Dr Chaudhary, Shri Dilip Ghosh, Smt Rinku Majumder Ghosh, and Mahacharya Sarkar in the pavilion.": [(
        "Dr Chaudhary, Shri Dilip Ghosh, Smt Rinku Majumder Ghosh and Mahacharya Sarkar with the gathering.",
        "सभा के साथ डॉ. चौधरी, श्री दिलीप घोष, श्रीमती रिंकू मजुमदार घोष और महाचार्य सरकार।",
        "সভায় ড. চৌধুরী, শ্রী দিলীপ ঘোষ, শ্রীমতী রিঙ্কু মজুমদার ঘোষ ও মহাচার্য সরকার।")],
    "Before Durga. Smt Rinku Majumder Ghosh in the centre.": [(
        "Smt Rinku Majumder Ghosh before Ma Durga, with guests of the Puja.",
        "माँ दुर्गा के सामने श्रीमती रिंकू मजुमदार घोष, पूजा के अतिथियों के साथ।",
        "মা দুর্গার সামনে শ্রীমতী রিঙ্কু মজুমদার ঘোষ, পুজোর অতিথিদের সঙ্গে।")],
    "Seated in the pavilion:": [(
        "Seated in the Puja prangan: Dr Chaudhary, Shri Dilip Ghosh and Smt Rinku Majumder Ghosh.",
        "पूजा प्रांगण में बैठे डॉ. चौधरी, श्री दिलीप घोष और श्रीमती रिंकू मजुमदार घोष।",
        "পুজো প্রাঙ্গণে উপবিষ্ট ড. চৌধুরী, শ্রী দিলীপ ঘোষ ও শ্রীমতী রিঙ্কু মজুমদার ঘোষ।")],
    "Shri Dilip Ghosh speaking, seated.": [(
        "Shri Dilip Ghosh addresses the sabha, Dr Chaudhary beside him.",
        "सभा को संबोधित करते श्री दिलीप घोष, पास में डॉ. चौधरी।",
        "সভায় বলছেন শ্রী দিলীপ ঘোষ, পাশে ড. চৌধুরী।")],
    "At the microphone, with Smt Rinku Majumder Ghosh.": [(
        "Krishi Barta with Shri Dilip Ghosh, Dr Chaudhary, Mahacharya Sarkar and Smt Rinku Majumder Ghosh.",
        "श्री दिलीप घोष, डॉ. चौधरी, महाचार्य सरकार और श्रीमती रिंकू मजुमदार घोष के साथ कृषिवार्ता।",
        "শ্রী দিলীপ ঘোষ, ড. চৌধুরী, মহাচার্য সরকার ও শ্রীমতী রিঙ্কু মজুমদার ঘোষের সঙ্গে কৃষিবার্তা।")],
    "Shri Dilip Ghosh and Smt Rinku Majumder Ghosh.": [(
        "Shri Dilip Ghosh and Smt Rinku Majumder Ghosh on the farm.",
        "खेत पर श्री दिलीप घोष और श्रीमती रिंकू मजुमदार घोष।",
        "খামারে শ্রী দিলীপ ঘোষ ও শ্রীমতী রিঙ্কু মজুমদার ঘোষ।")],
    "Smt Rinku Majumder Ghosh with two men": [(
        "Shri Dilip Ghosh speaks on the farm, Smt Rinku Majumder Ghosh beside him.",
        "खेत पर बोलते श्री दिलीप घोष, पास में श्रीमती रिंकू मजुमदार घोष।",
        "খামারে বলছেন শ্রী দিলীপ ঘোষ, পাশে শ্রীমতী রিঙ্কু মজুমদার ঘোষ।")],
    "The gathering under the bamboo roof.": [(
        "The gathering under the canopy of the Puja prangan.",
        "पूजा प्रांगण की छतरी के नीचे सभा।",
        "পুজো প্রাঙ্গণের চাঁদোয়ার নিচে সমাগম।")],
    "Papers in hand during the reading of the names.": [(
        "The list of the new state committee is read out.",
        "नई राज्य समिति की सूची पढ़ी जाती है।",
        "নতুন রাজ্য কমিটির তালিকা পড়া হচ্ছে।")],
    "The sheet being read.": [(
        "Mahacharya Sarkar, Dr Chaudhary and Shri Dilip Ghosh over the list of names.",
        "नामों की सूची के साथ महाचार्य सरकार, डॉ. चौधरी और श्री दिलीप घोष।",
        "নামের তালিকা হাতে মহাচার্য সরকার, ড. চৌধুরী ও শ্রী দিলীপ ঘোষ।")],
    "Three men with the letter.": [(
        "Appointments to the state committee, in the presence of the National President.",
        "राष्ट्रीय अध्यक्ष की उपस्थिति में राज्य समिति की नियुक्तियाँ।",
        "জাতীয় সভাপতির উপস্থিতিতে রাজ্য কমিটির নিয়োগ।")],
    "Mahacharya Sarkar at the microphone. Twenty-six seconds.": [(
        "Mahacharya Sarkar announces the new state committee.",
        "महाचार्य सरकार नई राज्य समिति की घोषणा करते हुए।",
        "নতুন রাজ্য কমিটির ঘোষণা করছেন মহাচার্য সরকার।")],
    "Mahacharya Sarkar reads the sheet.": [(
        "Mahacharya Sarkar reads the nine names.",
        "महाचार्य सरकार नौ नाम पढ़ते हुए।",
        "ন’টি নাম পড়ছেন মহাচার্য সরকার।")],
    "Smt Rinku Majumder Ghosh speaks. Thirteen seconds.": [(
        "Smt Rinku Majumder Ghosh, Adhyaksha of the Mahila Mandal, speaks.",
        "महिला मंडल की अध्यक्षा श्रीमती रिंकू मजुमदार घोष बोलती हैं।",
        "বলছেন মহিলা মণ্ডলের অধ্যক্ষা শ্রীমতী রিঙ্কু মজুমদার ঘোষ।")],
    "The gathering inside the pavilion.": [(
        "Inside the Puja prangan during the sabha.",
        "सभा के दौरान पूजा प्रांगण में।",
        "সভা চলাকালীন পুজো প্রাঙ্গণে।")],
    "Krishi Barta with the minister and the group.": [(
        "Krishi Barta with Shri Dilip Ghosh and the Samaj: the full conversation.",
        "श्री दिलीप घोष और समाज के साथ कृषिवार्ता: पूरी बातचीत।",
        "শ্রী দিলীপ ঘোষ ও সমাজের সঙ্গে কৃষিবার্তা: পুরো কথোপকথন।")],
    "Krishi Barta with Smt Rinku Majumder Ghosh. Four minutes": [(
        "Krishi Barta with Smt Rinku Majumder Ghosh: the full conversation.",
        "श्रीमती रिंकू मजुमदार घोष के साथ कृषिवार्ता: पूरी बातचीत।",
        "শ্রীমতী রিঙ্কু মজুমদার ঘোষের সঙ্গে কৃষিবার্তা: পুরো কথোপকথন।")],

    # ---- footer
    "Photographs made at Munshir Bheri": [(
        "Pratyabartan · Durga Puja 2026 · Jointly organised by KarmYog for the 21st Century and Bharatiya Krishak Samaj.",
        "प्रत्यावर्तन · दुर्गा पूजा 2026 · KarmYog for the 21st Century और भारतीय कृषक समाज का संयुक्त आयोजन।",
        "প্রত্যাবর্তন · দুর্গাপুজো ২০২৬ · KarmYog for the 21st Century ও ভারতীয় কৃষক সমাজের যৌথ আয়োজন।")],
}

# A paragraph that introduces the National President's link to the Bengal unit, added after the opening.
INTRO_3 = (
    "Dr Chaudhary, National President of Bharatiya Krishak Samaj, had appointed Mahacharya Sourabh J. Sarkar President of the Samaj in West Bengal in New Delhi on 30 June 2026. In October he came to see what the Bengal unit had built: a Puja that honours the annadata, and the stage from which the Krishi Ratna League sets out across the state.",
    "भारतीय कृषक समाज के राष्ट्रीय अध्यक्ष डॉ. चौधरी ने 30 जून 2026 को नई दिल्ली में महाचार्य सौरभ जे. सरकार को पश्चिम बंगाल में समाज का अध्यक्ष नियुक्त किया था। अक्टूबर में वे यह देखने आए कि बंगाल इकाई ने क्या रचा है: अन्नदाता का सम्मान करने वाली एक पूजा, और वह मंच जहाँ से कृषि रत्न लीग पूरे राज्य में आगे बढ़ती है।",
    "ভারতীয় কৃষক সমাজের জাতীয় সভাপতি ড. চৌধুরী ৩০ জুন ২০২৬ নয়াদিল্লিতে মহাচার্য শৌরভ জে. সরকারকে পশ্চিমবঙ্গে সমাজের সভাপতি নিযুক্ত করেছিলেন। অক্টোবরে তিনি দেখতে এলেন বাংলার শাখা কী গড়ে তুলেছে: অন্নদাতাকে সম্মান জানানোর এক পুজো, আর সেই মঞ্চ, যেখান থেকে কৃষি রত্ন লীগ সারা রাজ্যে যাত্রা শুরু করছে।",
)

ATTR = re.compile(r'data-en="([^"]*)" data-hi="([^"]*)" data-bn="([^"]*)">([^<]*)<')


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    html = SRC.read_text(encoding="utf-8")
    queues = {k: list(v) for k, v in NEW.items()}
    keys = sorted(NEW, key=len, reverse=True)  # longest prefix wins
    used = 0

    def sub(m):
        nonlocal used
        old = m.group(1)
        for k in keys:
            if old == k or (old.startswith(k) and len(k) > 12):
                if not queues[k]:
                    raise SystemExit(f"more matches than replacements for: {k}")
                en, hi, bn = queues[k].pop(0)
                used += 1
                return f'data-en="{esc(en)}" data-hi="{esc(hi)}" data-bn="{esc(bn)}">{esc(en)}<'
        return m.group(0)

    html = ATTR.sub(sub, html)
    left = {k: v for k, v in queues.items() if v}
    if left:
        raise SystemExit("unused replacements: " + ", ".join(left))

    # Third opening paragraph.
    anchor = '\n  </div>\n  </section>\n\n  <figure class="plate plate--durga"'
    assert anchor in html, "intro anchor"
    p3 = f'\n    <p data-reveal data-en="{esc(INTRO_3[0])}" data-hi="{esc(INTRO_3[1])}" data-bn="{esc(INTRO_3[2])}">{esc(INTRO_3[0])}</p>'
    html = html.replace(anchor, p3 + anchor, 1)

    # Drop the end note and the empty films row: the page speaks as the site, not about itself.
    html = re.sub(r'\n  <!-- Films of the visit\..*?</section>\n', "\n", html, flags=re.S)

    SRC.write_text(html, encoding="utf-8", newline="\n")
    print(f"replaced {used} strings, added the opening paragraph, removed the films section")


if __name__ == "__main__":
    main()
