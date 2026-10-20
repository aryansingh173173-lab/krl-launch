"""Second pass on the copy, after reading the organisers' related sites.

Sources: bks-pujoo.vercel.app/site (Durga Puja 2026), bks-pujo-demo.vercel.app (partner briefing:
Nabapatrika, homecoming, the wetland hosts), krl-media-connect-bengal-2026.vercel.app (the League's
launch on 14 September, Dr Chaudhary's video keynote, Smt Rinku Majumder Ghosh's address),
krl-site.vercel.app and krl-teams-redesign.vercel.app (5,000 farmers, 15 zonal teams, the line
"the field is the ground, the farmer is the champion"), bkswbengal.org (the unit formed in June 2026).

Run once: python tools/copy_v3.py   (edits src/index.html in place; exact matches only)
"""
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src" / "index.html"

# old English line -> (en, hi, bn)
NEW = {
    "Pratyabartan means return.": (
        "Pratyabartan means homecoming. Every Durga Puja is one: Ma Durga returns to her father’s house with her children, and Bengal comes out of doors to welcome her. This Puja also brings the festival home to the harvest it was always timed to. Ma Durga arrives with the Nabapatrika, the nine plants, and Durga Puja 2026 puts soil, seed, water and the farming family at the centre of the pandal, the first part of a three-year journey from roots to possibility, and from possibility to prosperity.",
        "प्रत्यावर्तन का अर्थ है घर लौटना। हर दुर्गा पूजा एक घर-वापसी है: माँ दुर्गा अपने बच्चों के साथ पिता के घर लौटती हैं, और पूरा बंगाल उनके स्वागत में घर से बाहर निकल आता है। यह पूजा इस पर्व को उस फ़सल के पास भी लौटाती है जिससे यह सदा जुड़ा रहा है। माँ दुर्गा नवपत्रिका, यानी नौ पौधों के साथ आती हैं, और दुर्गा पूजा 2026 मिट्टी, बीज, पानी और किसान परिवार को पंडाल के केंद्र में रखती है। यह तीन वर्ष की यात्रा का पहला पड़ाव है: जड़ों से संभावना तक, और संभावना से समृद्धि तक।",
        "প্রত্যাবর্তন মানে ঘরে ফেরা। প্রতিটি দুর্গাপুজোই এক ঘরে ফেরা: মা দুর্গা ছেলেমেয়েদের নিয়ে বাপের বাড়ি আসেন, আর গোটা বাংলা তাঁকে বরণ করতে পথে নামে। এই পুজো উৎসবকে ফিরিয়ে আনে সেই ফসলের কাছেও, যার সঙ্গে সে চিরকাল বাঁধা। মা দুর্গা আসেন নবপত্রিকা, অর্থাৎ ন’টি গাছ সঙ্গে নিয়ে, আর দুর্গাপুজো ২০২৬ মাটি, বীজ, জল আর কৃষক পরিবারকে মণ্ডপের কেন্দ্রে রেখেছে। এ তিন বছরের যাত্রার প্রথম পর্ব: শিকড় থেকে সম্ভাবনা, সম্ভাবনা থেকে সমৃদ্ধি।"),
    "The Puja prangan stands on an island": (
        "The Puja prangan stands on an island in the East Kolkata Wetlands at Munshir Bheri, Salt Lake Sector V, among the fishing community of the bheri. In forty-five days the ground went from a dump yard to a working integrated farm, where paddy and vegetables, a lotus pond and fish, animals, compost and trees each feed the next, set around Mayer Bari, the pandal of Ma Durga. The farm is the live model of the Krishi Ratna League. It is a biophilic Durga Puja: the worship and the living farm are one experience, walked through rather than read about.",
        "पूजा प्रांगण मुंशीर भेड़ी, साल्ट लेक सेक्टर पांच में ईस्ट कोलकाता वेटलैंड्स के एक टापू पर है, भेड़ी के मछुआरा समुदाय के बीच। पैंतालीस दिनों में यह ज़मीन कूड़े के मैदान से एक चलता-फिरता एकीकृत खेत बन गई, जहाँ धान और सब्ज़ियाँ, कमल का तालाब और मछलियाँ, पशु, खाद और पेड़ एक-दूसरे को पोषण देते हैं, और इनके बीच है मायेर बाड़ी, माँ दुर्गा का पंडाल। यह खेत कृषि रत्न लीग का जीवंत मॉडल है। यह एक बायोफ़िलिक दुर्गा पूजा है: पूजा और जीवंत खेत एक ही अनुभव हैं, जिन्हें पढ़ा नहीं, घूमकर देखा जाता है।",
        "পুজো প্রাঙ্গণ মুন্সির ভেড়িতে, সল্টলেক সেক্টর ফাইভে, পূর্ব কলকাতা জলাভূমির একটি দ্বীপে, ভেড়ির মৎস্যজীবী মানুষদের মাঝে। পঁয়তাল্লিশ দিনে এই জমি আবর্জনার স্তূপ থেকে হয়ে উঠেছে এক সচল সমন্বিত খামার, যেখানে ধান আর সবজি, পদ্মপুকুর আর মাছ, পশু, জৈবসার আর গাছ একে অন্যকে পুষ্টি জোগায়, আর তার মাঝখানে মায়ের বাড়ি, মা দুর্গার মণ্ডপ। এই খামারই কৃষি রত্ন লীগের জীবন্ত মডেল। এ এক বায়োফিলিক দুর্গাপুজো: পুজো আর জীবন্ত খামার একই অভিজ্ঞতা, যা পড়ে নয়, ঘুরে দেখে বোঝা যায়।"),
    "Dr Chaudhary, National President of Bharatiya Krishak Samaj, had appointed": (
        "The West Bengal unit of Bharatiya Krishak Samaj was formed in June 2026 under the direction of its National President, Dr Krishan Bir Chaudhary, who appointed Mahacharya Sourabh J. Sarkar State President in New Delhi on 30 June. On 14 September, when the Krishi Ratna League was placed before Bengal at Rabindra Okakura Bhawan, Dr Chaudhary addressed the hall by video. In October he came to the Puja in person, to see the League’s live farm and a Durga Puja built around the annadata.",
        "भारतीय कृषक समाज की पश्चिम बंगाल इकाई जून 2026 में राष्ट्रीय अध्यक्ष डॉ. कृष्ण बीर चौधरी के निर्देशन में बनी, और 30 जून को नई दिल्ली में उन्होंने महाचार्य सौरभ जे. सरकार को प्रदेश अध्यक्ष नियुक्त किया। 14 सितंबर को, जब रवींद्र ओकाकुरा भवन में कृषि रत्न लीग बंगाल के सामने रखी गई, डॉ. चौधरी ने वीडियो के माध्यम से सभा को संबोधित किया। अक्टूबर में वे स्वयं पूजा में आए, लीग का जीवंत खेत और अन्नदाता के इर्द-गिर्द रची गई दुर्गा पूजा देखने।",
        "ভারতীয় কৃষক সমাজের পশ্চিমবঙ্গ শাখা গঠিত হয় জুন ২০২৬-এ, জাতীয় সভাপতি ড. কৃষ্ণবীর চৌধুরীর নির্দেশনায়। ৩০ জুন নয়াদিল্লিতে তিনি মহাচার্য শৌরভ জে. সরকারকে রাজ্য সভাপতি নিযুক্ত করেন। ১৪ সেপ্টেম্বর রবীন্দ্র ওকাকুরা ভবনে যখন কৃষি রত্ন লীগ বাংলার সামনে আনা হয়, ড. চৌধুরী ভিডিওর মাধ্যমে সভায় বক্তব্য রাখেন। অক্টোবরে তিনি নিজে এলেন পুজোয়, লীগের জীবন্ত খামার আর অন্নদাতাকে ঘিরে গড়া দুর্গাপুজো দেখতে।"),
    "Saptami, the day of the Nabapatrika, began": (
        "Saptami is the morning of the Nabapatrika, when nine plants, paddy among them, are bathed at first light and worshipped as the Goddess herself, the oldest sign that Durga Puja is a harvest festival. Dr Chaudhary’s day began with a sitting in the Puja prangan at 10.43 a.m., under a bamboo canopy with the wetland and the towers of Sector V open behind. Shri Dilip Ghosh, in a white kurta and a tricolour stole, spoke with the circle, while a screen beside them carried the Krishi Ratna League.",
        "सप्तमी नवपत्रिका की सुबह है, जब धान समेत नौ पौधों को भोर में स्नान कराकर स्वयं देवी के रूप में पूजा जाता है। यही सबसे पुराना संकेत है कि दुर्गा पूजा फ़सल का उत्सव है। डॉ. चौधरी का दिन सुबह 10.43 बजे पूजा प्रांगण में एक बैठक से शुरू हुआ, बाँस की छतरी के नीचे, पीछे खुली जलाभूमि और सेक्टर पांच की इमारतें। सफेद कुर्ते और तिरंगे स्टोल में श्री दिलीप घोष ने सबसे बात की, और पास की स्क्रीन पर कृषि रत्न लीग थी।",
        "সপ্তমী নবপত্রিকার সকাল, যখন ধানসহ ন’টি গাছকে ভোরে স্নান করিয়ে স্বয়ং দেবী রূপে পুজো করা হয়। দুর্গাপুজো যে আসলে ফসলের উৎসব, এ তারই সবচেয়ে পুরনো চিহ্ন। ড. চৌধুরীর দিন শুরু হল সকাল ১০টা ৪৩-এ পুজো প্রাঙ্গণে এক বৈঠকে, বাঁশের চাঁদোয়ার নিচে, পিছনে খোলা জলাভূমি আর সেক্টর ফাইভের বাড়ি। সাদা কুর্তা আর তেরঙ্গা উত্তরীয়তে শ্রী দিলীপ ঘোষ সবার সঙ্গে কথা বলেন, আর পাশের পর্দায় ছিল কৃষি রত্ন লীগ।"),
    "Smt Rinku Majumder Ghosh, Adhyaksha of the Mahila Mandal of Bharatiya Krishak Samaj, also sat": (
        "Smt Rinku Majumder Ghosh, Adhyaksha of the Mahila Mandal of Bharatiya Krishak Samaj, whose address at the League’s launch in September put women farmers at its heart, also sat with Krishi Barta to speak about the Puja and its farm.",
        "भारतीय कृषक समाज के महिला मंडल की अध्यक्षा श्रीमती रिंकू मजुमदार घोष, जिनके सितंबर के संबोधन ने लीग के केंद्र में महिला किसानों को रखा, ने भी कृषिवार्ता से पूजा और उसके खेत के बारे में बात की।",
        "ভারতীয় কৃষক সমাজের মহিলা মণ্ডলের অধ্যক্ষা শ্রীমতী রিঙ্কু মজুমদার ঘোষ, সেপ্টেম্বরে লীগের সূচনায় যাঁর ভাষণ মহিলা কৃষকদের লীগের কেন্দ্রে এনেছিল, তিনিও কৃষিবার্তার সঙ্গে পুজো আর তার খামার নিয়ে কথা বলেন।"),
    "At 12.45 p.m. Dr Chaudhary was welcomed onto the integrated farm": (
        "At 12.45 p.m. Dr Chaudhary was welcomed onto the integrated farm, the Krishi Ratna League’s live model, with Mahacharya Sarkar at his side. He walked the paths between the beds, the bamboo trellises, the hanging clay pots and the green-roofed huts, through ground that only weeks earlier had been a dump yard.",
        "दोपहर 12.45 बजे डॉ. चौधरी का एकीकृत खेत पर, जो कृषि रत्न लीग का जीवंत मॉडल है, स्वागत हुआ; साथ में महाचार्य सरकार थे। वे क्यारियों, बाँस के मचानों, टँगे मिट्टी के घड़ों और हरी छत वाली झोंपड़ियों के बीच के रास्तों पर चले, उस ज़मीन पर जो कुछ ही हफ़्ते पहले कूड़े का मैदान थी।",
        "দুপুর ১২টা ৪৫-এ সমন্বিত খামারে, কৃষি রত্ন লীগের জীবন্ত মডেলে, ড. চৌধুরীকে বরণ করা হয়, পাশে মহাচার্য সরকার। তিনি হাঁটলেন বেড, বাঁশের মাচা, ঝুলন্ত মাটির হাঁড়ি আর সবুজ ছাউনির কুঁড়েঘরের মাঝের পথ ধরে, সেই জমিতে, যা কয়েক সপ্তাহ আগেও ছিল আবর্জনার স্তূপ।"),
    "In the Puja prangan, under the bamboo and lattice canopy": (
        "In the Puja prangan, under the bamboo and lattice canopy beside Mayer Bari, the Krishi Ratna League anthem film was unveiled. Shri Dilip Ghosh held the tablet and the microphone as the film played, Dr Chaudhary watching from the next seat and Smt Rinku Majumder Ghosh on the minister’s other side. The League will train 5,000 farmers across Bengal in smart farming and integrated farming, then judge them in open competition, in fifteen zonal teams from the Himalayan Giants of the hills to the Sundarban Strikers of the 24 Parganas. Its line is simple: the field is the ground, the farmer is the champion.",
        "मायेर बाड़ी के पास, पूजा प्रांगण में बाँस और जाली की छतरी के नीचे, कृषि रत्न लीग की गान-फ़िल्म का अनावरण हुआ। फ़िल्म चलते समय श्री दिलीप घोष ने टैबलेट और माइक्रोफोन थामे रखा, बगल की सीट से डॉ. चौधरी देख रहे थे और मंत्री के दूसरी ओर श्रीमती रिंकू मजुमदार घोष बैठी थीं। यह लीग बंगाल के 5,000 किसानों को स्मार्ट खेती और एकीकृत खेती का प्रशिक्षण देगी और फिर खुली प्रतियोगिता में परखेगी, पंद्रह ज़ोनल टीमों में, पहाड़ों के हिमालयन जायंट्स से लेकर चौबीस परगना के सुंदरबन स्ट्राइकर्स तक। इसका मंत्र सीधा है: खेत ही मैदान है, किसान ही चैंपियन।",
        "মায়ের বাড়ির পাশে, পুজো প্রাঙ্গণে বাঁশ আর জালির চাঁদোয়ার নিচে উন্মোচিত হল কৃষি রত্ন লীগের সঙ্গীত-চলচ্চিত্র। ছবি চলার সময় শ্রী দিলীপ ঘোষের হাতে ছিল ট্যাবলেট আর মাইক্রোফোন, পাশের আসন থেকে দেখছিলেন ড. চৌধুরী, আর মন্ত্রীর অন্য পাশে শ্রীমতী রিঙ্কু মজুমদার ঘোষ। এই লীগ বাংলার ৫,০০০ কৃষককে স্মার্ট ফার্মিং ও সমন্বিত চাষের প্রশিক্ষণ দেবে, তারপর খোলা প্রতিযোগিতায় যাচাই করবে, পনেরোটি জোনাল দলে, পাহাড়ের হিমালয়ান জায়ান্টস থেকে চব্বিশ পরগনার সুন্দরবন স্ট্রাইকার্স পর্যন্ত। তার মূল কথা সহজ: খেতই মাঠ, কৃষকই চ্যাম্পিয়ন।"),
    "occasions": (
        "zonal teams in the Krishi Ratna League",
        "कृषि रत्न लीग की ज़ोनल टीमें",
        "কৃষি রত্ন লীগের জোনাল দল"),
    "Ma Durga at the Pratyabartan Puja, Mahishasuramardini": (
        "Ma Durga in Mayer Bari, Mahishasuramardini, with Ganesh, Lakshmi, Saraswati and Kartik: the heart of the Pratyabartan Puja prangan.",
        "मायेर बाड़ी में माँ दुर्गा, महिषासुरमर्दिनी, साथ में गणेश, लक्ष्मी, सरस्वती और कार्तिक: प्रत्यावर्तन पूजा प्रांगण का हृदय।",
        "মায়ের বাড়িতে মা দুর্গা, মহিষাসুরমর্দিনী, সঙ্গে গণেশ, লক্ষ্মী, সরস্বতী ও কার্তিক: প্রত্যাবর্তন পুজো প্রাঙ্গণের হৃদয়।"),
}


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    import re
    html = SRC.read_text(encoding="utf-8")
    pat = re.compile(r'data-en="([^"]*)" data-hi="([^"]*)" data-bn="([^"]*)">([^<]*)<')
    done = set()

    def sub(m):
        old = m.group(1)
        for k, (en, hi, bn) in NEW.items():
            if old == k or (len(k) > 12 and old.startswith(k)):
                if k in done:
                    raise SystemExit(f"matched twice: {k}")
                done.add(k)
                return f'data-en="{esc(en)}" data-hi="{esc(hi)}" data-bn="{esc(bn)}">{esc(en)}<'
        return m.group(0)

    html = pat.sub(sub, html)
    missing = set(NEW) - done
    if missing:
        raise SystemExit("not found: " + ", ".join(missing))
    html = html.replace('data-count="3">3<', 'data-count="15">15<')
    SRC.write_text(html, encoding="utf-8", newline="\n")
    print(f"updated {len(done)} lines")


if __name__ == "__main__":
    main()
