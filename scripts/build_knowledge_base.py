"""Authoring source for the curated AgroCare AI knowledge base.

The app reads data/knowledge_base.json. Keeping the content here makes bulk
editing and validation easier. Run `python scripts/build_knowledge_base.py`.

Guidance is deliberately conservative and educational: it avoids product
dosages and tells growers to follow local extension advice and product labels.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ENTRIES = [
    {
        "id": "apple_scab",
        "crop": "Apple", "crop_hi": "सेब",
        "disease": "Apple scab", "disease_hi": "सेब पपड़ी रोग",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Venturia inaequalis",
        "symptoms": [
            "Olive-green to dark, velvety spots on leaves, often near veins.",
            "Spots may enlarge, coalesce and cause yellowing or early leaf drop.",
            "Dark, rough, scabby lesions can appear on fruit and young twigs.",
        ],
        "symptoms_hi": [
            "पत्तियों पर, अक्सर शिराओं के पास, जैतूनी-हरे से गहरे मखमली धब्बे।",
            "धब्बे बढ़कर मिल सकते हैं और पत्तियों का पीलापन या समय से पहले गिरना हो सकता है।",
            "फल और नई टहनियों पर गहरे, खुरदरे, पपड़ीदार घाव दिख सकते हैं।",
        ],
        "treatment": [
            "Remove and destroy fallen leaves and badly infected fruit; do not compost them.",
            "Prune to open the canopy and improve air movement and sunlight penetration.",
            "Use a locally registered scab fungicide at the growth stages recommended by your extension service; rotate active ingredients.",
        ],
        "treatment_hi": [
            "गिरी हुई पत्तियों और बुरी तरह संक्रमित फलों को हटाकर नष्ट करें; उन्हें कम्पोस्ट न बनाएँ।",
            "हवा और धूप पहुँचाने के लिए पेड़ की छँटाई करें।",
            "स्थानीय कृषि विस्तार सेवा द्वारा सुझाए गए विकास चरणों पर पंजीकृत स्कैब फफूंदनाशक का उपयोग करें; दवाओं को बदल-बदल कर लगाएँ।",
        ],
        "prevention": [
            "Choose scab-resistant apple varieties where they suit your region.",
            "Rake and bury or remove leaf litter at the end of the season.",
            "Avoid dense planting and overhead irrigation that keeps foliage wet.",
        ],
        "prevention_hi": [
            "जहाँ संभव हो, स्कैब-प्रतिरोधी सेब की किस्में चुनें।",
            "सीज़न के अंत में गिरी पत्तियों को इकट्ठा करके दबाएँ या हटाएँ।",
            "घने रोपण और ऊपर से सिंचाई से बचें, जिससे पत्तियाँ गीली रहती हैं।",
        ],
        "seek_help": "Ask a local horticulture officer before using fungicides, especially close to harvest.",
        "seek_help_hi": "फफूंदनाशक का उपयोग करने से पहले, विशेषकर फसल कटाई के पास, स्थानीय बागवानी अधिकारी से सलाह लें।",
    },
    {
        "id": "apple_black_rot",
        "crop": "Apple", "crop_hi": "सेब",
        "disease": "Apple black rot", "disease_hi": "सेब काला सड़न",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "high",
        "pathogen": "Botryosphaeria obtusa",
        "symptoms": [
            "Small purple leaf spots that enlarge into ‘frog-eye’ lesions with tan centres.",
            "Sunken dark cankers on branches and dead wood.",
            "Fruit develops brown rot, often with concentric rings, and may become a black mummy.",
        ],
        "symptoms_hi": [
            "छोटे बैंगनी धब्बे जो बड़े होकर हल्के भूरे केंद्र वाले ‘मेंढक-नेत्र’ घाव बन जाते हैं।",
            "टहनियों और मृत लकड़ी पर धँसे हुए गहरे कैंकर।",
            "फलों में भूरी सड़न, अक्सर गोल छल्लों के साथ, होती है और वे काले सूखे फल बन सकते हैं।",
        ],
        "treatment": [
            "Remove mummified fruit, dead spurs and cankered branches; destroy the material.",
            "Prune affected trees in dry weather and disinfect pruning tools between cuts.",
            "Apply a registered protectant fungicide from bud break through the wet season, following local guidance.",
        ],
        "treatment_hi": [
            "सूखे फल, मृत टहनियाँ और कैंकर वाली शाखाएँ हटाकर नष्ट करें।",
            "सूखे मौसम में छँटाई करें और काटने के बीच औज़ारों को कीटाणुरहित करें।",
            "स्थानीय सलाह के अनुसार कली फूटने से गीले मौसम तक पंजीकृत सुरक्षात्मक फफूंदनाशक लगाएँ।",
        ],
        "prevention": [
            "Keep orchards free of dead wood, fallen fruit and leftover pruning debris.",
            "Maintain tree vigour with balanced nutrition and good water management.",
            "Inspect trees after hail or insect damage, as wounds invite infection.",
        ],
        "prevention_hi": [
            "बाग को मृत लकड़ी, गिरे फल और छँटाई के कचरे से मुक्त रखें।",
            "संतुलित पोषण और सही जल प्रबंधन से पेड़ों को स्वस्थ रखें।",
            "ओलावृष्टि या कीट क्षति के बाद पेड़ों की जाँच करें, क्योंकि घाव संक्रमण का द्वार बनते हैं।",
        ],
        "seek_help": "Consult an orchard adviser if cankers are spreading; severely affected trees may need removal.",
        "seek_help_hi": "यदि कैंकर फैल रहे हों तो बागवानी विशेषज्ञ से सलाह लें; बुरी तरह प्रभावित पेड़ हटाने पड़ सकते हैं।",
    },
    {
        "id": "apple_cedar_apple_rust",
        "crop": "Apple", "crop_hi": "सेब",
        "disease": "Cedar apple rust", "disease_hi": "सीडर-सेब रतुआ",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Gymnosporangium juniperi-virginianae",
        "symptoms": [
            "Bright yellow-orange spots on the upper leaf surface, sometimes with a red rim.",
            "Raised, tube-like spore structures develop on the leaf underside.",
            "Fruit may show orange lesions and young shoots can be distorted.",
        ],
        "symptoms_hi": [
            "पत्ती की ऊपरी सतह पर चमकीले पीले-नारंगी धब्बे, कभी-कभी लाल किनारे के साथ।",
            "पत्ती के नीचे उभरी, नली जैसी बीजाणु संरचनाएँ बनती हैं।",
            "फलों पर नारंगी घाव दिख सकते हैं और नई टहनियाँ विकृत हो सकती हैं।",
        ],
        "treatment": [
            "Where practical, remove nearby juniper or cedar hosts that carry the rust galls.",
            "Apply a registered rust fungicide during the spring infection window, as advised locally.",
            "Remove heavily infected fruit and leaves to reduce pressure.",
        ],
        "treatment_hi": [
            "जहाँ संभव हो, पास के जुनिपर या सीडर पौधे हटाएँ जिन पर रतुआ गॉल होते हैं।",
            "वसंत के संक्रमण काल में स्थानीय सलाह के अनुसार पंजीकृत रतुआ फफूंदनाशक लगाएँ।",
            "बुरी तरह संक्रमित फल और पत्तियाँ हटाएँ ताकि रोग का दबाव कम हो।",
        ],
        "prevention": [
            "Plant rust-resistant apple cultivars in regions where cedar apple rust is common.",
            "Avoid planting new apples immediately downwind of infected junipers.",
            "Monitor new growth in spring, when orange lesions first appear.",
        ],
        "prevention_hi": [
            "जहाँ सीडर-सेब रतुआ आम है, वहाँ रतुआ-प्रतिरोधी सेब किस्में लगाएँ।",
            "संक्रमित जुनिपर के ठीक नीचे की ओर नए सेब के पौधे न लगाएँ।",
            "वसंत में नई बढ़वार की निगरानी करें, जब नारंगी घाव पहली बार दिखते हैं।",
        ],
        "seek_help": "Confirm the alternate host with your extension service before removing landscape trees.",
        "seek_help_hi": "परिदृश्य के पेड़ हटाने से पहले कृषि विस्तार सेवा से वैकल्पिक मेज़बान पौधे की पुष्टि कराएँ।",
    },
    {
        "id": "apple_healthy",
        "crop": "Apple", "crop_hi": "सेब",
        "disease": "Healthy apple leaf", "disease_hi": "स्वस्थ सेब की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are evenly green with no obvious spots, lesions or fuzzy growth.",
            "Edges are intact and the leaf surface is not distorted or curled.",
        ],
        "symptoms_hi": [
            "पत्तियाँ समान रूप से हरी हैं, उन पर स्पष्ट धब्बे, घाव या रोमिल वृद्धि नहीं है।",
            "किनारे साबुत हैं और पत्ती की सतह विकृत या मुड़ी हुई नहीं है।",
        ],
        "treatment": [
            "No disease treatment is needed from this image alone.",
            "Continue normal orchard care, irrigation and balanced nutrition.",
        ],
        "treatment_hi": [
            "केवल इस तस्वीर के आधार पर किसी रोग-उपचार की आवश्यकता नहीं है।",
            "सामान्य बाग देखभाल, सिंचाई और संतुलित पोषण जारी रखें।",
        ],
        "prevention": [
            "Scout leaves and fruit regularly, especially after rain.",
            "Keep pruning tools clean and remove fallen fruit and leaves.",
            "Avoid overhead irrigation that keeps the canopy wet for long periods.",
        ],
        "prevention_hi": [
            "नियमित रूप से पत्तियों और फलों की निगरानी करें, विशेषकर बारिश के बाद।",
            "छँटाई के औज़ार साफ रखें और गिरे फल-पत्ते हटाएँ।",
            "ऊपर से सिंचाई से बचें जिससे पेड़ की छतरी लंबे समय तक गीली रहती है।",
        ],
        "seek_help": "If symptoms appear later, upload a close, well-lit photo of the affected area.",
        "seek_help_hi": "यदि बाद में लक्षण दिखें, तो प्रभावित हिस्से की नज़दीक से अच्छी रोशनी वाली तस्वीर अपलोड करें।",
    },
    {
        "id": "blueberry_healthy",
        "crop": "Blueberry", "crop_hi": "ब्लूबेरी",
        "disease": "Healthy blueberry leaf", "disease_hi": "स्वस्थ ब्लूबेरी की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are uniform green with intact margins and no visible lesions.",
            "No powdery coating, webbing or distorted new growth is present.",
        ],
        "symptoms_hi": [
            "पत्तियाँ एक समान हरी, किनारे साबुत और कोई दिखने वाला घाव नहीं।",
            "कोई सफेद पाउडर, जाला या विकृत नई बढ़वार नहीं दिखती।",
        ],
        "treatment": [
            "No treatment is indicated for a healthy-looking leaf.",
            "Maintain soil acidity and steady moisture as recommended for blueberries.",
        ],
        "treatment_hi": [
            "स्वस्थ दिखने वाली पत्ती के लिए किसी उपचार की आवश्यकता नहीं।",
            "ब्लूबेरी के लिए सुझाए अनुसार मिट्टी की अम्लता और नमी बनाए रखें।",
        ],
        "prevention": [
            "Mulch to conserve moisture and keep roots cool.",
            "Prune old canes to improve airflow.",
            "Check plants weekly during wet weather for early spots or mildew.",
        ],
        "prevention_hi": [
            "नमी बनाए रखने और जड़ों को ठंडा रखने के लिए मल्च करें।",
            "हवा के प्रवाह के लिए पुरानी टहनियाँ छाँटें।",
            "गीले मौसम में हर सप्ताह पौधों पर शुरुआती धब्बे या फफूंदी की जाँच करें।",
        ],
        "seek_help": "A single leaf photo cannot confirm whole-plant health; inspect the bush as a whole.",
        "seek_help_hi": "एक पत्ती की तस्वीर पूरे पौधे के स्वास्थ्य की पुष्टि नहीं कर सकती; पूरे पौधे की जाँच करें।",
    },
    {
        "id": "cherry_powdery_mildew",
        "crop": "Cherry", "crop_hi": "चेरी",
        "disease": "Cherry powdery mildew", "disease_hi": "चेरी की ख़स्ता फफूंदी",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Podosphaera clandestina",
        "symptoms": [
            "White to grey powdery patches on young leaves and shoots.",
            "Leaves may curl, pucker or become stunted at the tips.",
            "Severe infections can coat fruit stems and reduce fruit quality.",
        ],
        "symptoms_hi": [
            "नई पत्तियों और टहनियों पर सफेद से भूरे रंग का पाउडर जैसा आवरण।",
            "पत्तियाँ मुड़ सकती हैं, सिकुड़ सकती हैं या सिरों पर छोटी रह सकती हैं।",
            "गंभीर संक्रमण फलों के डंठल को ढक सकता है और फल की गुणवत्ता घटा सकता है।",
        ],
        "treatment": [
            "Remove and destroy heavily affected shoot tips and leaves.",
            "Open the canopy with pruning so leaves dry quickly.",
            "Use a registered mildew control product or sulfur, following label and temperature limits.",
        ],
        "treatment_hi": [
            "बुरी तरह प्रभावित टहनियों के सिरे और पत्तियाँ हटाकर नष्ट करें।",
            "छँटाई से हवा का प्रवाह बढ़ाएँ जिससे पत्तियाँ जल्दी सूखें।",
            "लेबल और तापमान सीमाओं का पालन करते हुए पंजीकृत फफूंदनाशक या सल्फर का उपयोग करें।",
        ],
        "prevention": [
            "Avoid excessive nitrogen, which encourages soft, susceptible growth.",
            "Space trees for airflow and irrigate at the base rather than overhead.",
            "Remove volunteer cherry suckers that can harbour mildew.",
        ],
        "prevention_hi": [
            "अधिक नाइट्रोजन से बचें, जिससे कोमल और संवेदनशील बढ़वार होती है।",
            "हवा के लिए पेड़ों में दूरी रखें और जड़ों पर सिंचाई करें, ऊपर से नहीं।",
            "जंगली चेरी की टहनियाँ हटाएँ जो फफूंदी को शरण दे सकती हैं।",
        ],
        "seek_help": "Check local rules before using sulfur in hot weather, as leaf burn can occur.",
        "seek_help_hi": "गर्म मौसम में सल्फर उपयोग से पहले स्थानीय नियम देखें, क्योंकि पत्तियाँ जल सकती हैं।",
    },
    {
        "id": "cherry_healthy",
        "crop": "Cherry", "crop_hi": "चेरी",
        "disease": "Healthy cherry leaf", "disease_hi": "स्वस्थ चेरी की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are evenly green, flat and free of powdery patches.",
            "No shot-holes, brown spots or curled shoot tips are visible.",
        ],
        "symptoms_hi": [
            "पत्तियाँ समान हरी, सपाट और पाउडर जैसे धब्बों से मुक्त हैं।",
            "कोई छेद, भूरे धब्बे या मुड़े टहनी-सिरे नहीं दिखते।",
        ],
        "treatment": [
            "No treatment is needed based on this image.",
            "Continue routine watering, pruning and nutrition.",
        ],
        "treatment_hi": [
            "इस तस्वीर के आधार पर किसी उपचार की आवश्यकता नहीं।",
            "नियमित सिंचाई, छँटाई और पोषण जारी रखें।",
        ],
        "prevention": [
            "Prune annually to keep the canopy open.",
            "Clean up fallen leaves and fruit to reduce disease carry-over.",
            "Inspect the underside of leaves after humid spells.",
        ],
        "prevention_hi": [
            "हर साल छँटाई करें ताकि पेड़ की छतरी खुली रहे।",
            "गिरी पत्तियाँ और फल साफ करें ताकि रोग अगले सीज़न में न फैले।",
            "नमी भरे मौसम के बाद पत्तियों के नीचे की जाँच करें।",
        ],
        "seek_help": "If gumming, cankers or sudden wilting appear, consult an orchard specialist.",
        "seek_help_hi": "यदि गोंद निकलना, कैंकर या अचानक मुरझाना दिखे, तो बाग विशेषज्ञ से सलाह लें।",
    },
    {
        "id": "corn_cercospora_leaf_spot",
        "crop": "Corn", "crop_hi": "मक्का",
        "disease": "Gray leaf spot (Cercospora)", "disease_hi": "धूसर पत्ती धब्बा (सर्कोस्पोरा)",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Cercospora zeae-maydis",
        "symptoms": [
            "Long, rectangular grey-brown lesions that run between leaf veins.",
            "Lesions may merge and blight large areas of the leaf.",
            "Lower leaves are usually affected first, especially after humid weather.",
        ],
        "symptoms_hi": [
            "पत्ती की शिराओं के बीच लंबे, आयताकार भूरे-धूसर घाव।",
            "घाव मिलकर पत्ती के बड़े हिस्से को प्रभावित कर सकते हैं।",
            "आमतौर पर निचली पत्तियाँ पहले प्रभावित होती हैं, विशेषकर नम मौसम के बाद।",
        ],
        "treatment": [
            "Remove or incorporate crop residue after harvest where feasible.",
            "Apply a labelled foliar fungicide when lesions are spreading on the upper leaves, as advised locally.",
            "Avoid working through wet foliage, which can move spores.",
        ],
        "treatment_hi": [
            "जहाँ संभव हो, कटाई के बाद फसल अवशेष हटाएँ या मिट्टी में मिलाएँ।",
            "जब ऊपरी पत्तियों पर घाव फैल रहे हों, स्थानीय सलाह के अनुसार पंजीकृत पत्ती फफूंदनाशक लगाएँ।",
            "गीली पत्तियों के बीच काम करने से बचें, इससे बीजाणु फैल सकते हैं।",
        ],
        "prevention": [
            "Rotate corn with a non-host crop for at least one season.",
            "Plant hybrids with good gray leaf spot resistance.",
            "Manage residue and avoid continuous corn on the same field.",
        ],
        "prevention_hi": [
            "कम से कम एक सीज़न मक्का को गैर-मेज़बान फसल के साथ बदलें।",
            "धूसर पत्ती धब्बा प्रतिरोधी हाइब्रिड लगाएँ।",
            "फसल अवशेष प्रबंधित करें और एक ही खेत में लगातार मक्का न लगाएँ।",
        ],
        "seek_help": "If lesions reach the ear leaf early, seek advice on a fungicide decision.",
        "seek_help_hi": "यदि घाव जल्दी भुट्टे वाली पत्ती तक पहुँचें, तो फफूंदनाशक के निर्णय के लिए सलाह लें।",
    },
    {
        "id": "corn_common_rust",
        "crop": "Corn", "crop_hi": "मक्का",
        "disease": "Common rust", "disease_hi": "सामान्य रतुआ",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Puccinia sorghi",
        "symptoms": [
            "Small, cinnamon-brown pustules on both leaf surfaces.",
            "Pustules rupture and release reddish-brown spores.",
            "Heavy infection can cause premature leaf death and reduced yield.",
        ],
        "symptoms_hi": [
            "पत्ती की दोनों सतहों पर छोटे, दालचीनी-भूरे फफोले।",
            "फफोले फटकर लाल-भूरे बीजाणु छोड़ते हैं।",
            "गंभीर संक्रमण से पत्तियाँ समय से पहले मर सकती हैं और उपज घट सकती है।",
        ],
        "treatment": [
            "Most field infections do not require treatment; monitor spread.",
            "If rust appears early and is spreading rapidly, consult an agronomist about a registered fungicide.",
            "Keep plants well nourished but avoid excessive nitrogen.",
        ],
        "treatment_hi": [
            "अधिकांश खेत संक्रमणों में उपचार की आवश्यकता नहीं होती; फैलाव की निगरानी करें।",
            "यदि रतुआ जल्दी आए और तेज़ी से फैले, तो कृषि विशेषज्ञ से पंजीकृत फफूंदनाशक पर सलाह लें।",
            "पौधों को पर्याप्त पोषण दें पर अधिक नाइट्रोजन से बचें।",
        ],
        "prevention": [
            "Grow rust-resistant corn hybrids.",
            "Plant early when local conditions allow, to reduce exposure.",
            "Remove volunteer corn that can carry rust between seasons.",
        ],
        "prevention_hi": [
            "रतुआ-प्रतिरोधी मक्का हाइब्रिड लगाएँ।",
            "स्थानीय परिस्थिति अनुसार जल्दी बुवाई करें ताकि संपर्क कम हो।",
            "सीज़न के बीच रतुआ फैलाने वाली स्वयं उगी मक्का हटाएँ।",
        ],
        "seek_help": "Distinguish rust from other leaf spots before spraying; a clear close-up helps.",
        "seek_help_hi": "छिड़काव से पहले रतुआ को अन्य पत्ती धब्बों से पहचानें; नज़दीक की साफ तस्वीर मदद करती है।",
    },
    {
        "id": "corn_northern_leaf_blight",
        "crop": "Corn", "crop_hi": "मक्का",
        "disease": "Northern corn leaf blight", "disease_hi": "उत्तरी मक्का पत्ती झुलसा",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "high",
        "pathogen": "Exserohilum turcicum",
        "symptoms": [
            "Long, cigar-shaped grey-green lesions on leaves.",
            "Lesions turn tan and may join to blight large sections.",
            "Heavy disease can reduce photosynthesis and ear fill.",
        ],
        "symptoms_hi": [
            "पत्तियों पर लंबे, सिगार जैसे धूसर-हरे घाव।",
            "घाव भूरे हो जाते हैं और मिलकर पत्ती के बड़े हिस्से को झुलसा सकते हैं।",
            "गंभीर रोग प्रकाश संश्लेषण और दाने भरने को घटा सकता है।",
        ],
        "treatment": [
            "Remove or bury crop residue after harvest.",
            "Use a registered fungicide if lesions appear early on susceptible hybrids, following local thresholds.",
            "Avoid overhead irrigation that prolongs leaf wetness.",
        ],
        "treatment_hi": [
            "कटाई के बाद फसल अवशेष हटाएँ या दबाएँ।",
            "संवेदनशील हाइब्रिड पर जल्दी घाव दिखें तो स्थानीय सीमा के अनुसार पंजीकृत फफूंदनाशक लगाएँ।",
            "ऊपर से सिंचाई से बचें जिससे पत्तियाँ देर तक गीली रहें।",
        ],
        "prevention": [
            "Choose hybrids with northern leaf blight resistance.",
            "Rotate with soybean or another non-host crop.",
            "Reduce surface residue through tillage where erosion risk allows.",
        ],
        "prevention_hi": [
            "उत्तरी पत्ती झुलसा प्रतिरोधी हाइब्रिड चुनें।",
            "सोयाबीन या अन्य गैर-मेज़बान फसल के साथ फसल चक्र अपनाएँ।",
            "जहाँ मिट्टी कटाव का जोखिम न हो, अवशेष कम करने के लिए जुताई करें।",
        ],
        "seek_help": "Early-season lesions on the upper canopy warrant a professional assessment.",
        "seek_help_hi": "शुरुआती मौसम में ऊपरी पत्तियों पर घाव दिखें तो विशेषज्ञ मूल्यांकन कराएँ।",
    },
    {
        "id": "corn_healthy",
        "crop": "Corn", "crop_hi": "मक्का",
        "disease": "Healthy corn leaf", "disease_hi": "स्वस्थ मक्का पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Long leaves are uniform green with no long lesions or pustules.",
            "Leaf margins are intact and the plant stands upright.",
        ],
        "symptoms_hi": [
            "लंबी पत्तियाँ एक समान हरी हैं, कोई लंबे घाव या फफोले नहीं।",
            "पत्ती के किनारे साबुत हैं और पौधा सीधा खड़ा है।",
        ],
        "treatment": [
            "No treatment is indicated from this image.",
            "Continue balanced fertilisation and appropriate irrigation.",
        ],
        "treatment_hi": [
            "इस तस्वीर से किसी उपचार की आवश्यकता नहीं।",
            "संतुलित खाद और उचित सिंचाई जारी रखें।",
        ],
        "prevention": [
            "Scout lower and upper leaves weekly during humid periods.",
            "Rotate crops and manage residue.",
            "Avoid excessive plant density that traps humidity.",
        ],
        "prevention_hi": [
            "नम मौसम में हर सप्ताह निचली और ऊपरी पत्तियों की निगरानी करें।",
            "फसल चक्र अपनाएँ और अवशेष प्रबंधित करें।",
            "अधिक घनत्व से बचें जिससे नमी रुकती है।",
        ],
        "seek_help": "If yellowing or wilting develops, check roots and water management as well as leaves.",
        "seek_help_hi": "यदि पीलापन या मुरझाना हो, पत्तियों के साथ जड़ें और सिंचाई प्रबंधन भी जाँचें।",
    },
    {
        "id": "grape_black_rot",
        "crop": "Grape", "crop_hi": "अंगूर",
        "disease": "Grape black rot", "disease_hi": "अंगूर काला सड़न",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "high",
        "pathogen": "Guignardia bidwellii",
        "symptoms": [
            "Small tan leaf spots with dark brown borders.",
            "Fruit softens, turns brown and then shrivels into hard black mummies.",
            "Black lesions may also appear on shoots and tendrils.",
        ],
        "symptoms_hi": [
            "पत्तियों पर छोटे हल्के भूरे धब्बे जिनके किनारे गहरे भूरे होते हैं।",
            "फल मुलायम होकर भूरे रंग के हो जाते हैं और फिर कठोर काले सूखे फल बन जाते हैं।",
            "टहनियों और प्रतानों पर भी काले घाव दिख सकते हैं।",
        ],
        "treatment": [
            "Remove and destroy mummified berries and infected canes during pruning.",
            "Keep the canopy open and remove excess leaves around clusters.",
            "Use registered black rot fungicides from early shoot growth through fruit set, per local guidance.",
        ],
        "treatment_hi": [
            "छँटाई के समय सूखे फल और संक्रमित टहनियाँ हटाकर नष्ट करें।",
            "पत्तों की छतरी खुली रखें और गुच्छों के आसपास अतिरिक्त पत्तियाँ हटाएँ।",
            "स्थानीय सलाह के अनुसार नई बढ़वार से फल बनने तक पंजीकृत ब्लैक रॉट फफूंदनाशक लगाएँ।",
        ],
        "prevention": [
            "Train vines for good airflow and sunlight.",
            "Remove wild grapes and volunteer vines near the vineyard.",
            "Clean up fallen leaves and fruit at the end of the season.",
        ],
        "prevention_hi": [
            "बेलों को हवा और धूप मिले ऐसे प्रशिक्षित करें।",
            "बाग के पास जंगली अंगूर और स्वयं उगी बेलें हटाएँ।",
            "सीज़न के अंत में गिरी पत्तियाँ और फल साफ करें।",
        ],
        "seek_help": "Black rot spreads quickly in warm, wet weather; seek advice early if mummies are common.",
        "seek_help_hi": "गर्म-नम मौसम में ब्लैक रॉट तेज़ी से फैलता है; सूखे फल अधिक दिखें तो जल्दी सलाह लें।",
    },
    {
        "id": "grape_esca_black_measles",
        "crop": "Grape", "crop_hi": "अंगूर",
        "disease": "Esca (black measles)", "disease_hi": "एस्का (काला खसरा)",
        "category": "Wood decay fungal complex", "category_hi": "लकड़ी क्षय फंगल समूह",
        "severity": "high",
        "pathogen": "Phaeomoniella, Phaeoacremonium and related fungi",
        "symptoms": [
            "Tiger-stripe pattern of yellow or red-brown areas between leaf veins.",
            "Dark spotting on berries; severe cases cause sudden vine collapse.",
            "Cross-sections of older wood may show dark, decayed tissue.",
        ],
        "symptoms_hi": [
            "पत्ती की शिराओं के बीच पीले या लाल-भूरे रंग की बाघ-धारी जैसी धारियाँ।",
            "फलों पर गहरे धब्बे; गंभीर मामलों में बेल अचानक सूख सकती है।",
            "पुरानी लकड़ी के कटे हिस्से में गहरा, सड़ा ऊतक दिख सकता है।",
        ],
        "treatment": [
            "Remove severely affected vines and dead wood; do not leave infected prunings nearby.",
            "Prune during dry weather and protect large pruning wounds as recommended locally.",
            "There is no reliable curative spray once wood decay is established; manage vine stress and nutrition.",
        ],
        "treatment_hi": [
            "बुरी तरह प्रभावित बेलें और मृत लकड़ी हटाएँ; संक्रमित कटे अवशेष पास न छोड़ें।",
            "सूखे मौसम में छँटाई करें और बड़े घावों को स्थानीय सलाह अनुसार सुरक्षित करें।",
            "लकड़ी की सड़न बन जाने पर भरोसेमंद इलाज नहीं है; बेल का तनाव और पोषण प्रबंधित करें।",
        ],
        "prevention": [
            "Use certified, clean planting material.",
            "Avoid large pruning wounds and prune in dry conditions.",
            "Disinfect tools between vines and remove dead wood promptly.",
        ],
        "prevention_hi": [
            "प्रमाणित और स्वच्छ रोपण सामग्री का उपयोग करें।",
            "बड़े छँटाई घावों से बचें और सूखे मौसम में छँटाई करें।",
            "बेलों के बीच औज़ार कीटाणुरहित करें और मृत लकड़ी तुरंत हटाएँ।",
        ],
        "seek_help": "Esca is complex and easily confused with other decline disorders; involve a viticulture adviser.",
        "seek_help_hi": "एस्का जटिल है और अन्य कमज़ोरी रोगों से मिलता-जुलता है; अंगूर विशेषज्ञ को शामिल करें।",
    },
    {
        "id": "grape_leaf_blight",
        "crop": "Grape", "crop_hi": "अंगूर",
        "disease": "Grape leaf blight (Isariopsis)", "disease_hi": "अंगूर पत्ती झुलसा (इसारियोप्सिस)",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Pseudocercospora vitis",
        "symptoms": [
            "Angular brown lesions between veins, often with a yellowish halo.",
            "Leaves may yellow and drop prematurely in severe cases.",
            "Dark olive sporulation can be visible on the underside in humid weather.",
        ],
        "symptoms_hi": [
            "शिराओं के बीच कोणीय भूरे घाव, अक्सर पीले घेरे के साथ।",
            "गंभीर मामलों में पत्तियाँ पीली होकर समय से पहले गिर सकती हैं।",
            "नम मौसम में पत्ती के नीचे जैतूनी रंग की बीजाणु परत दिख सकती है।",
        ],
        "treatment": [
            "Remove fallen leaves and improve canopy airflow.",
            "Apply a registered foliar fungicide if the disease is spreading early in the season.",
            "Avoid excessive nitrogen that produces dense, shaded foliage.",
        ],
        "treatment_hi": [
            "गिरी पत्तियाँ हटाएँ और पत्तों की छतरी में हवा का प्रवाह बढ़ाएँ।",
            "यदि सीज़न की शुरुआत में रोग फैल रहा हो तो पंजीकृत पत्ती फफूंदनाशक लगाएँ।",
            "अधिक नाइट्रोजन से बचें जो घनी और छायादार पत्तियाँ बनाता है।",
        ],
        "prevention": [
            "Train and prune vines for good light penetration.",
            "Keep the vineyard floor clean of infected leaves.",
            "Monitor after warm rain and act on early lesions.",
        ],
        "prevention_hi": [
            "अच्छी रोशनी के लिए बेलों को प्रशिक्षित और छाँटें।",
            "बाग की ज़मीन संक्रमित पत्तियों से साफ रखें।",
            "गर्म बारिश के बाद निगरानी करें और शुरुआती घाव पर कार्रवाई करें।",
        ],
        "seek_help": "Confirm with an extension pathologist if leaf loss is severe, as several grape diseases look similar.",
        "seek_help_hi": "पत्ती गिरना गंभीर हो तो कृषि रोग विशेषज्ञ से पुष्टि कराएँ, क्योंकि कई अंगूर रोग मिलते-जुलते दिखते हैं।",
    },
    {
        "id": "grape_healthy",
        "crop": "Grape", "crop_hi": "अंगूर",
        "disease": "Healthy grape leaf", "disease_hi": "स्वस्थ अंगूर की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaf is uniform green with clean margins and no brown lesions.",
            "No powdery coating, downy fuzz or distortion is visible.",
        ],
        "symptoms_hi": [
            "पत्ती एक समान हरी, किनारे साफ और कोई भूरा घाव नहीं।",
            "कोई सफेद पाउडर, नीचे की ओर रोम या विकृति नहीं दिखती।",
        ],
        "treatment": [
            "No treatment is indicated from this image.",
            "Continue canopy management and balanced irrigation.",
        ],
        "treatment_hi": [
            "इस तस्वीर से किसी उपचार की आवश्यकता नहीं।",
            "पत्तों की छतरी का प्रबंधन और संतुलित सिंचाई जारी रखें।",
        ],
        "prevention": [
            "Remove excess shoots and leaves to improve airflow.",
            "Avoid wetting foliage during irrigation.",
            "Scout the underside of leaves after rain.",
        ],
        "prevention_hi": [
            "हवा के प्रवाह के लिए अतिरिक्त टहनियाँ और पत्तियाँ हटाएँ।",
            "सिंचाई के दौरान पत्तियों को गीला करने से बचें।",
            "बारिश के बाद पत्तियों के नीचे की जाँच करें।",
        ],
        "seek_help": "Healthy leaves do not rule out fruit or wood diseases; inspect the whole vine.",
        "seek_help_hi": "स्वस्थ पत्तियाँ फल या लकड़ी के रोगों को नहीं नकारतीं; पूरी बेल की जाँच करें।",
    },
    {
        "id": "orange_huanglongbing",
        "crop": "Orange", "crop_hi": "संतरा",
        "disease": "Huanglongbing (citrus greening)", "disease_hi": "हुआंगलोंगबिंग (सिट्रस ग्रीनिंग)",
        "category": "Bacterial disease", "category_hi": "जीवाणु रोग",
        "severity": "very_high",
        "pathogen": "Candidatus Liberibacter asiaticus",
        "symptoms": [
            "Blotchy, asymmetric yellow mottling of leaves that crosses veins.",
            "Yellow shoots, sparse canopy and small, lopsided, bitter fruit.",
            "Fruit may remain green at the stylar end and seeds abort.",
        ],
        "symptoms_hi": [
            "पत्तियों पर असममित, धब्बेदार पीलापन जो शिराओं को पार करता है।",
            "पीली टहनियाँ, कम घनी छतरी और छोटे, एकतरफा, कड़वे फल।",
            "फल का निचला सिरा हरा रह सकता है और बीज विकसित नहीं होते।",
        ],
        "treatment": [
            "There is no cure for an infected tree. Remove and destroy confirmed infected trees to protect nearby orchards.",
            "Control the Asian citrus psyllid vector with integrated pest management as directed locally.",
            "Support tree health with water and balanced nutrition, but do not expect this to eliminate the pathogen.",
        ],
        "treatment_hi": [
            "संक्रमित पेड़ का इलाज नहीं है। पास के बागों की सुरक्षा के लिए पुष्टि किए गए संक्रमित पेड़ हटाकर नष्ट करें।",
            "एशियाई सिट्रस सिलिड कीट का स्थानीय निर्देशानुसार एकीकृत कीट प्रबंधन करें।",
            "पानी और संतुलित पोषण से पेड़ का स्वास्थ्य सहारा दें, पर इससे रोगज़नक खत्म होने की उम्मीद न रखें।",
        ],
        "prevention": [
            "Plant only certified disease-free nursery trees.",
            "Inspect new trees and nursery stock carefully for psyllids and mottling.",
            "Use coordinated area-wide psyllid monitoring and control.",
        ],
        "prevention_hi": [
            "केवल प्रमाणित रोग-मुक्त नर्सरी पौधे लगाएँ।",
            "नए पौधों और नर्सरी सामग्री में सिलिड और धब्बों की सावधानी से जाँच करें।",
            "क्षेत्रव्यापी समन्वित सिलिड निगरानी और नियंत्रण अपनाएँ।",
        ],
        "seek_help": "Huanglongbing is a serious regulated disease. Contact your local plant-protection authority for confirmation.",
        "seek_help_hi": "हुआंगलोंगबिंग गंभीर और नियंत्रित रोग है। पुष्टि के लिए स्थानीय पादप-संरक्षण प्राधिकरण से संपर्क करें।",
    },
    {
        "id": "peach_bacterial_spot",
        "crop": "Peach", "crop_hi": "आड़ू",
        "disease": "Peach bacterial spot", "disease_hi": "आड़ू जीवाणु धब्बा",
        "category": "Bacterial disease", "category_hi": "जीवाणु रोग",
        "severity": "moderate",
        "pathogen": "Xanthomonas arboricola pv. pruni",
        "symptoms": [
            "Small, water-soaked dark spots on leaves that may drop out, leaving shot-holes.",
            "Leaves yellow and fall prematurely in severe infections.",
            "Fruit shows small dark scabs, pitting and sometimes cracks.",
        ],
        "symptoms_hi": [
            "पत्तियों पर छोटे, पानी जैसे गहरे धब्बे जो सूखकर गिर सकते हैं और छेद बना सकते हैं।",
            "गंभीर संक्रमण में पत्तियाँ पीली होकर समय से पहले गिरती हैं।",
            "फलों पर छोटे गहरे घाव, गड्ढे और कभी-कभी दरारें दिखती हैं।",
        ],
        "treatment": [
            "Remove heavily infected shoots and fallen leaves.",
            "Apply copper-based or other labelled bactericide according to local extension guidance; avoid unnecessary sprays.",
            "Maintain tree vigour and avoid drought stress.",
        ],
        "treatment_hi": [
            "बुरी तरह संक्रमित टहनियाँ और गिरी पत्तियाँ हटाएँ।",
            "स्थानीय विस्तार सलाह अनुसार कॉपर-आधारित या पंजीकृत जीवाणुनाशक लगाएँ; अनावश्यक छिड़काव से बचें।",
            "पेड़ की ताकत बनाए रखें और सूखे का तनाव न होने दें।",
        ],
        "prevention": [
            "Choose resistant peach varieties where available.",
            "Avoid overhead irrigation and working among wet trees.",
            "Prune for airflow and remove wild Prunus hosts nearby.",
        ],
        "prevention_hi": [
            "जहाँ उपलब्ध हो, प्रतिरोधी आड़ू किस्में चुनें।",
            "ऊपर से सिंचाई और गीले पेड़ों के बीच काम करने से बचें।",
            "हवा के लिए छँटाई करें और पास के जंगली प्रूनस पौधे हटाएँ।",
        ],
        "seek_help": "Copper products can injure peach foliage; confirm rates and timing with a local adviser.",
        "seek_help_hi": "कॉपर उत्पाद आड़ू की पत्तियों को नुकसान पहुँचा सकते हैं; मात्रा और समय स्थानीय सलाहकार से पुष्टि करें।",
    },
    {
        "id": "peach_healthy",
        "crop": "Peach", "crop_hi": "आड़ू",
        "disease": "Healthy peach leaf", "disease_hi": "स्वस्थ आड़ू की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are uniform green, smooth and free of shot-holes.",
            "No yellow halos, powdery growth or curled margins are visible.",
        ],
        "symptoms_hi": [
            "पत्तियाँ एक समान हरी, चिकनी और बिना छेद के हैं।",
            "कोई पीला घेरा, पाउडर जैसी वृद्धि या मुड़े किनारे नहीं दिखते।",
        ],
        "treatment": [
            "No treatment is needed based on this image.",
            "Continue normal orchard care and monitoring.",
        ],
        "treatment_hi": [
            "इस तस्वीर के आधार पर उपचार की आवश्यकता नहीं।",
            "सामान्य बाग देखभाल और निगरानी जारी रखें।",
        ],
        "prevention": [
            "Inspect new growth after windy or rainy weather.",
            "Remove fallen leaves and fruit from around the tree.",
            "Prune to keep the canopy open and dry.",
        ],
        "prevention_hi": [
            "हवा या बारिश के बाद नई बढ़वार की जाँच करें।",
            "पेड़ के आसपास गिरी पत्तियाँ और फल हटाएँ।",
            "पेड़ की छतरी खुली और सूखी रखने के लिए छँटाई करें।",
        ],
        "seek_help": "If fruit develops dark spots, consult a fruit-crop adviser for a field diagnosis.",
        "seek_help_hi": "यदि फलों पर गहरे धब्बे बनें, तो फल विशेषज्ञ से खेत में जाँच कराएँ।",
    },
    {
        "id": "pepper_bell_bacterial_spot",
        "crop": "Bell pepper", "crop_hi": "शिमला मिर्च",
        "disease": "Bacterial spot", "disease_hi": "जीवाणु धब्बा",
        "category": "Bacterial disease", "category_hi": "जीवाणु रोग",
        "severity": "high",
        "pathogen": "Xanthomonas species",
        "symptoms": [
            "Small water-soaked spots on leaves that turn brown with yellow halos.",
            "Leaves may drop, exposing fruit to sunscald.",
            "Raised, scabby dark spots appear on fruit, reducing market value.",
        ],
        "symptoms_hi": [
            "पत्तियों पर छोटे पानी जैसे धब्बे जो पीले घेरे के साथ भूरे हो जाते हैं।",
            "पत्तियाँ गिर सकती हैं, जिससे फल धूप से जल सकते हैं।",
            "फलों पर उभरे, खुरदरे गहरे धब्बे बनते हैं जिससे बाज़ार मूल्य घटता है।",
        ],
        "treatment": [
            "Remove infected leaves and fruit; do not compost them.",
            "Use copper-based sprays combined with mancozeb where locally registered, following label directions.",
            "Avoid handling plants when wet and disinfect tools between plants.",
        ],
        "treatment_hi": [
            "संक्रमित पत्तियाँ और फल हटाएँ; उन्हें कम्पोस्ट न बनाएँ।",
            "जहाँ स्थानीय रूप से पंजीकृत हो, लेबल निर्देशानुसार कॉपर आधारित छिड़काव मैंकोजेब के साथ करें।",
            "गीले पौधों को छूने से बचें और पौधों के बीच औज़ार कीटाणुरहित करें।",
        ],
        "prevention": [
            "Use certified disease-free seed and transplants.",
            "Rotate away from peppers, tomatoes and eggplant for at least two years.",
            "Mulch and irrigate at the base to reduce splash dispersal.",
        ],
        "prevention_hi": [
            "प्रमाणित रोग-मुक्त बीज और पौध का उपयोग करें।",
            "शिमला मिर्च, टमाटर और बैंगन से कम से कम दो साल फसल चक्र बदलें।",
            "मल्च करें और जड़ों पर सिंचाई करें ताकि पानी के छींटों से रोग न फैले।",
        ],
        "seek_help": "Bacterial spot is difficult to control; early confirmation prevents unnecessary fungicide use.",
        "seek_help_hi": "जीवाणु धब्बा नियंत्रित करना कठिन है; जल्दी पुष्टि से अनावश्यक फफूंदनाशक बचता है।",
    },
    {
        "id": "pepper_bell_healthy",
        "crop": "Bell pepper", "crop_hi": "शिमला मिर्च",
        "disease": "Healthy bell pepper leaf", "disease_hi": "स्वस्थ शिमला मिर्च पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are uniform green with clean margins and no water-soaked spots.",
            "New growth is upright and not distorted or curled.",
        ],
        "symptoms_hi": [
            "पत्तियाँ एक समान हरी, किनारे साफ और कोई पानी जैसा धब्बा नहीं।",
            "नई बढ़वार सीधी है और विकृत या मुड़ी नहीं है।",
        ],
        "treatment": [
            "No treatment is indicated for this leaf.",
            "Continue consistent watering and balanced feeding.",
        ],
        "treatment_hi": [
            "इस पत्ती के लिए किसी उपचार की आवश्यकता नहीं।",
            "नियमित सिंचाई और संतुलित खाद जारी रखें।",
        ],
        "prevention": [
            "Water at the base to keep foliage dry.",
            "Space plants for airflow.",
            "Remove weeds and volunteer solanaceous plants that can host disease.",
        ],
        "prevention_hi": [
            "पत्तियाँ सूखी रखने के लिए जड़ों पर पानी दें।",
            "हवा के लिए पौधों में दूरी रखें।",
            "खरपतवार और स्वयं उगे सोलनेसी पौधे हटाएँ जो रोग की मेज़बानी कर सकते हैं।",
        ],
        "seek_help": "If spots develop after a storm, take a new photo of the affected leaves and fruit.",
        "seek_help_hi": "तूफान के बाद धब्बे बनें तो प्रभावित पत्तियों और फलों की नई तस्वीर लें।",
    },
    {
        "id": "potato_early_blight",
        "crop": "Potato", "crop_hi": "आलू",
        "disease": "Early blight", "disease_hi": "अगेती झुलसा",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Alternaria solani",
        "symptoms": [
            "Dark brown spots with concentric rings, mainly on older lower leaves.",
            "Yellow tissue surrounds spots and leaves may drop.",
            "Tuber lesions can be dark, sunken and corky.",
        ],
        "symptoms_hi": [
            "मुख्य रूप से पुरानी निचली पत्तियों पर गोल छल्लों वाले गहरे भूरे धब्बे।",
            "धब्बों के चारों ओर पीला ऊतक होता है और पत्तियाँ गिर सकती हैं।",
            "कंद पर गहरे, धँसे और कॉर्क जैसे घाव हो सकते हैं।",
        ],
        "treatment": [
            "Remove infected lower leaves and destroy crop debris after harvest.",
            "Keep plants adequately fed, especially nitrogen and potassium, without over-fertilising.",
            "Apply a labelled protectant fungicide when symptoms first appear, following local resistance guidance.",
        ],
        "treatment_hi": [
            "संक्रमित निचली पत्तियाँ हटाएँ और कटाई के बाद फसल अवशेष नष्ट करें।",
            "पौधों को पर्याप्त पोषण दें, विशेषकर नाइट्रोजन और पोटैशियम, पर अधिक खाद से बचें।",
            "लक्षण दिखते ही स्थानीय प्रतिरोध सलाह के अनुसार पंजीकृत सुरक्षात्मक फफूंदनाशक लगाएँ।",
        ],
        "prevention": [
            "Rotate potatoes with non-solanaceous crops for at least two years.",
            "Use certified seed tubers and resistant varieties where available.",
            "Mulch and irrigate evenly to reduce plant stress.",
        ],
        "prevention_hi": [
            "आलू को कम से कम दो साल गैर-सोलनेसी फसलों के साथ बदलें।",
            "प्रमाणित बीज कंद और जहाँ उपलब्ध हो प्रतिरोधी किस्में उपयोग करें।",
            "मल्च और समान सिंचाई से पौधे का तनाव कम करें।",
        ],
        "seek_help": "Distinguish early from late blight quickly; late blight can destroy a field within days.",
        "seek_help_hi": "अगेती और पिछेती झुलसा को जल्दी पहचानें; पिछेती झुलसा कुछ दिनों में खेत नष्ट कर सकता है।",
    },
    {
        "id": "potato_late_blight",
        "crop": "Potato", "crop_hi": "आलू",
        "disease": "Late blight", "disease_hi": "पिछेती झुलसा",
        "category": "Oomycete disease", "category_hi": "ओोमाइसीट रोग",
        "severity": "very_high",
        "pathogen": "Phytophthora infestans",
        "symptoms": [
            "Irregular, water-soaked grey-green lesions that spread rapidly.",
            "White fuzzy growth appears on the underside in humid weather.",
            "Entire plants can collapse and tubers develop reddish-brown rot.",
        ],
        "symptoms_hi": [
            "अनियमित, पानी जैसे धूसर-हरे घाव जो तेज़ी से फैलते हैं।",
            "नम मौसम में पत्ती के नीचे सफेद रोमिल वृद्धि दिखती है।",
            "पूरा पौधा गिर सकता है और कंदों में लाल-भूरी सड़न हो सकती है।",
        ],
        "treatment": [
            "Act immediately: remove and destroy infected plants or severely affected foliage; do not compost.",
            "Apply a locally recommended late-blight fungicide preventively to surrounding plants, following label directions.",
            "Harvest tubers only after foliage has died down and avoid harvesting in wet conditions.",
        ],
        "treatment_hi": [
            "तुरंत कार्रवाई करें: संक्रमित पौधे या बुरी तरह प्रभावित पत्तियाँ हटाकर नष्ट करें; कम्पोस्ट न बनाएँ।",
            "आसपास के पौधों पर स्थानीय सलाह अनुसार पिछेती झुलसा फफूंदनाशक निवारक रूप से लगाएँ।",
            "पत्तियाँ सूखने के बाद ही कंद निकालें और गीले मौसम में कटाई से बचें।",
        ],
        "prevention": [
            "Plant certified disease-free seed potatoes.",
            "Choose resistant varieties and avoid dense planting.",
            "Monitor weather-driven blight forecasts and act before symptoms spread.",
        ],
        "prevention_hi": [
            "प्रमाणित रोग-मुक्त बीज आलू लगाएँ।",
            "प्रतिरोधी किस्में चुनें और घने रोपण से बचें।",
            "मौसम आधारित झुलसा पूर्वानुमान देखें और लक्षण फैलने से पहले कार्रवाई करें।",
        ],
        "seek_help": "Late blight is an emergency. Contact your local agriculture office the same day if it is suspected.",
        "seek_help_hi": "पिछेती झुलसा आपातकाल है। संदेह होने पर उसी दिन स्थानीय कृषि कार्यालय से संपर्क करें।",
    },
    {
        "id": "potato_healthy",
        "crop": "Potato", "crop_hi": "आलू",
        "disease": "Healthy potato leaf", "disease_hi": "स्वस्थ आलू की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are uniform green with no water-soaked or target-like spots.",
            "Leaflets are firm and the plant is not collapsing.",
        ],
        "symptoms_hi": [
            "पत्तियाँ एक समान हरी हैं, कोई पानी जैसा या गोल छल्ले वाला धब्बा नहीं।",
            "पत्तियाँ मज़बूत हैं और पौधा गिर नहीं रहा।",
        ],
        "treatment": [
            "No treatment is indicated from this image.",
            "Continue hilling, irrigation and balanced nutrition.",
        ],
        "treatment_hi": [
            "इस तस्वीर से किसी उपचार की आवश्यकता नहीं।",
            "मिट्टी चढ़ाना, सिंचाई और संतुलित पोषण जारी रखें।",
        ],
        "prevention": [
            "Scout the field after cool, wet nights.",
            "Remove volunteer potatoes and cull piles.",
            "Avoid overhead irrigation late in the day.",
        ],
        "prevention_hi": [
            "ठंडी, गीली रातों के बाद खेत की निगरानी करें।",
            "स्वयं उगे आलू और हटाए गए कंदों के ढेर नष्ट करें।",
            "दिन के अंत में ऊपर से सिंचाई से बचें।",
        ],
        "seek_help": "Check tubers at harvest for rot, even if foliage looked healthy.",
        "seek_help_hi": "पत्तियाँ स्वस्थ दिखें तो भी कटाई के समय कंदों में सड़न की जाँच करें।",
    },
    {
        "id": "raspberry_healthy",
        "crop": "Raspberry", "crop_hi": "रसभरी",
        "disease": "Healthy raspberry leaf", "disease_hi": "स्वस्थ रसभरी की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are even green with no yellow mottling or purple spots.",
            "No webbing, powdery growth or curled tips are visible.",
        ],
        "symptoms_hi": [
            "पत्तियाँ समान हरी, न पीलापन न बैंगनी धब्बे।",
            "कोई जाला, पाउडर जैसी वृद्धि या मुड़े सिरे नहीं दिखते।",
        ],
        "treatment": [
            "No treatment is needed based on this image.",
            "Continue routine pruning and watering.",
        ],
        "treatment_hi": [
            "इस तस्वीर के आधार पर उपचार की आवश्यकता नहीं।",
            "नियमित छँटाई और सिंचाई जारी रखें।",
        ],
        "prevention": [
            "Remove old fruiting canes after harvest.",
            "Keep rows narrow and well ventilated.",
            "Inspect the underside of leaves for mites and aphids.",
        ],
        "prevention_hi": [
            "कटाई के बाद पुरानी फल देने वाली टहनियाँ हटाएँ।",
            "कतारें संकरी और हवादार रखें।",
            "पत्तियों के नीचे माइट और एफिड की जाँच करें।",
        ],
        "seek_help": "If canes wilt or show purple lesions, a cane disease may be present; seek local advice.",
        "seek_help_hi": "यदि टहनियाँ मुरझाएँ या बैंगनी घाव दिखें, तो तना रोग हो सकता है; स्थानीय सलाह लें।",
    },
    {
        "id": "soybean_healthy",
        "crop": "Soybean", "crop_hi": "सोयाबीन",
        "disease": "Healthy soybean leaf", "disease_hi": "स्वस्थ सोयाबीन पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are uniform green with no yellow or brown lesions.",
            "No powdery coating, stippling or distortion is visible.",
        ],
        "symptoms_hi": [
            "पत्तियाँ एक समान हरी, कोई पीला या भूरा घाव नहीं।",
            "कोई पाउडर, बिंदु-छिद्र या विकृति नहीं दिखती।",
        ],
        "treatment": [
            "No treatment is indicated for this leaf.",
            "Continue normal crop scouting and nutrition.",
        ],
        "treatment_hi": [
            "इस पत्ती के लिए किसी उपचार की आवश्यकता नहीं।",
            "सामान्य फसल निगरानी और पोषण जारी रखें।",
        ],
        "prevention": [
            "Rotate soybean with a non-host crop.",
            "Use certified seed and resistant varieties.",
            "Scout during humid periods for early leaf spots.",
        ],
        "prevention_hi": [
            "सोयाबीन को गैर-मेज़बान फसल के साथ बदलें।",
            "प्रमाणित बीज और प्रतिरोधी किस्में उपयोग करें।",
            "नम मौसम में शुरुआती पत्ती धब्बों की निगरानी करें।",
        ],
        "seek_help": "If yellowing is widespread, check roots for nematodes or waterlogging as well.",
        "seek_help_hi": "यदि पीलापन व्यापक हो, जड़ों में सूत्रकृमि या जलभराव की भी जाँच करें।",
    },
    {
        "id": "squash_powdery_mildew",
        "crop": "Squash", "crop_hi": "कद्दू",
        "disease": "Powdery mildew", "disease_hi": "ख़स्ता फफूंदी",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Podosphaera xanthii",
        "symptoms": [
            "White powdery spots on upper leaf surfaces that spread and merge.",
            "Leaves yellow, dry and may curl or die prematurely.",
            "Stems and fruit can also show white patches in severe cases.",
        ],
        "symptoms_hi": [
            "पत्ती की ऊपरी सतह पर सफेद पाउडर जैसे धब्बे जो फैलकर मिल जाते हैं।",
            "पत्तियाँ पीली, सूखी और समय से पहले मुड़ या मर सकती हैं।",
            "गंभीर मामलों में तनों और फलों पर भी सफेद धब्बे दिख सकते हैं।",
        ],
        "treatment": [
            "Remove heavily affected leaves and improve airflow.",
            "Use sulfur, potassium bicarbonate or another registered product; follow temperature and label restrictions.",
            "Avoid overhead watering, which raises humidity.",
        ],
        "treatment_hi": [
            "बुरी तरह प्रभावित पत्तियाँ हटाएँ और हवा का प्रवाह बढ़ाएँ।",
            "सल्फर, पोटैशियम बाइकार्बोनेट या अन्य पंजीकृत उत्पाद उपयोग करें; तापमान और लेबल निर्देश मानें।",
            "ऊपर से पानी देने से बचें, जिससे नमी बढ़ती है।",
        ],
        "prevention": [
            "Choose powdery-mildew-resistant squash varieties.",
            "Space plants and trellis where possible for airflow.",
            "Avoid excessive nitrogen and keep plants well watered.",
        ],
        "prevention_hi": [
            "ख़स्ता फफूंदी प्रतिरोधी कद्दू किस्में चुनें।",
            "हवा के लिए पौधों में दूरी रखें और जहाँ संभव हो सहारा दें।",
            "अधिक नाइट्रोजन से बचें और पौधों को पर्याप्त पानी दें।",
        ],
        "seek_help": "Severe mildew late in the season may only need vine removal, not spraying; ask an adviser.",
        "seek_help_hi": "सीज़न के अंत में गंभीर फफूंदी में छिड़काव के बजाय बेल हटाना पर्याप्त हो सकता है; सलाहकार से पूछें।",
    },
    {
        "id": "strawberry_leaf_scorch",
        "crop": "Strawberry", "crop_hi": "स्ट्रॉबेरी",
        "disease": "Leaf scorch", "disease_hi": "पत्ती झुलसा",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Diplocarpon earlianum",
        "symptoms": [
            "Small purple to brown spots that enlarge and develop grey centres.",
            "Leaf margins and tips look scorched and dry.",
            "Severe infections reduce vigour and fruit yield.",
        ],
        "symptoms_hi": [
            "छोटे बैंगनी से भूरे धब्बे जो बड़े होकर धूसर केंद्र बनाते हैं।",
            "पत्ती के किनारे और सिरे झुलसे और सूखे दिखते हैं।",
            "गंभीर संक्रमण पौधे की ताकत और फल उपज घटाते हैं।",
        ],
        "treatment": [
            "Remove old and infected leaves after harvest.",
            "Apply a registered strawberry fungicide during early infection, following local guidance.",
            "Renovate beds and avoid overcrowding.",
        ],
        "treatment_hi": [
            "कटाई के बाद पुरानी और संक्रमित पत्तियाँ हटाएँ।",
            "शुरुआती संक्रमण में स्थानीय सलाह अनुसार पंजीकृत स्ट्रॉबेरी फफूंदनाशक लगाएँ।",
            "क्यारियों की नवीनीकरण करें और अधिक भीड़ से बचें।",
        ],
        "prevention": [
            "Use certified disease-free transplants.",
            "Rotate beds and avoid replanting into old strawberry soil.",
            "Irrigate at the base and keep leaves dry.",
        ],
        "prevention_hi": [
            "प्रमाणित रोग-मुक्त पौध उपयोग करें।",
            "क्यारियाँ बदलें और पुरानी स्ट्रॉबेरी मिट्टी में दोबारा न लगाएँ।",
            "जड़ों पर सिंचाई करें और पत्तियाँ सूखी रखें।",
        ],
        "seek_help": "If plants decline despite fungicide, check for root or crown diseases.",
        "seek_help_hi": "फफूंदनाशक के बाद भी पौधे कमज़ोर रहें तो जड़ या तना रोगों की जाँच कराएँ।",
    },
    {
        "id": "strawberry_healthy",
        "crop": "Strawberry", "crop_hi": "स्ट्रॉबेरी",
        "disease": "Healthy strawberry leaf", "disease_hi": "स्वस्थ स्ट्रॉबेरी पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are bright green with clean margins and no purple spots.",
            "No grey centres, powdery growth or scorched edges are visible.",
        ],
        "symptoms_hi": [
            "पत्तियाँ चमकीली हरी, किनारे साफ और कोई बैंगनी धब्बा नहीं।",
            "कोई धूसर केंद्र, पाउडर जैसी वृद्धि या झुलसे किनारे नहीं दिखते।",
        ],
        "treatment": [
            "No treatment is indicated for this leaf.",
            "Continue regular watering and bed maintenance.",
        ],
        "treatment_hi": [
            "इस पत्ती के लिए किसी उपचार की आवश्यकता नहीं।",
            "नियमित सिंचाई और क्यारी देखभाल जारी रखें।",
        ],
        "prevention": [
            "Keep beds weed-free and well ventilated.",
            "Replace old plants with certified transplants.",
            "Avoid overhead irrigation in the evening.",
        ],
        "prevention_hi": [
            "क्यारियाँ खरपतवार-मुक्त और हवादार रखें।",
            "पुराने पौधों को प्रमाणित पौध से बदलें।",
            "शाम को ऊपर से सिंचाई से बचें।",
        ],
        "seek_help": "Check crowns and roots if leaves look healthy but plants are weak.",
        "seek_help_hi": "पत्तियाँ स्वस्थ दिखें पर पौधे कमज़ोर हों तो तना और जड़ें जाँचें।",
    },
    {
        "id": "tomato_bacterial_spot",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Bacterial spot", "disease_hi": "जीवाणु धब्बा",
        "category": "Bacterial disease", "category_hi": "जीवाणु रोग",
        "severity": "high",
        "pathogen": "Xanthomonas species",
        "symptoms": [
            "Small dark, water-soaked spots with yellow halos on leaves.",
            "Spots may merge and cause leaf yellowing and defoliation.",
            "Fruit develops small raised scabs with pale halos.",
        ],
        "symptoms_hi": [
            "पत्तियों पर पीले घेरे वाले छोटे गहरे, पानी जैसे धब्बे।",
            "धब्बे मिलकर पत्तियों का पीलापन और गिरना हो सकते हैं।",
            "फलों पर हल्के घेरे वाले छोटे उभरे घाव बनते हैं।",
        ],
        "treatment": [
            "Remove infected leaves and fruit; avoid composting diseased material.",
            "Use copper-based spray plus mancozeb where locally registered, following the label.",
            "Disinfect pruning tools and avoid working among wet plants.",
        ],
        "treatment_hi": [
            "संक्रमित पत्तियाँ और फल हटाएँ; रोगग्रस्त सामग्री को कम्पोस्ट न बनाएँ।",
            "जहाँ स्थानीय रूप से पंजीकृत हो, लेबल अनुसार कॉपर छिड़काव के साथ मैंकोजेब उपयोग करें।",
            "छँटाई के औज़ार कीटाणुरहित करें और गीले पौधों के बीच काम से बचें।",
        ],
        "prevention": [
            "Use certified pathogen-free seed and transplants.",
            "Rotate with a non-solanaceous crop for at least two years.",
            "Mulch and drip-irrigate to prevent splash dispersal.",
        ],
        "prevention_hi": [
            "प्रमाणित रोग-मुक्त बीज और पौध उपयोग करें।",
            "कम से कम दो साल गैर-सोलनेसी फसल के साथ चक्र अपनाएँ।",
            "मल्च और ड्रिप सिंचाई से पानी के छींटों को रोकें।",
        ],
        "seek_help": "Bacterial spot can be mistaken for early blight; confirmation helps avoid the wrong sprays.",
        "seek_help_hi": "जीवाणु धब्बा अगेती झुलसा जैसा लग सकता है; पुष्टि से गलत छिड़काव बचता है।",
    },
    {
        "id": "tomato_early_blight",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Early blight", "disease_hi": "अगेती झुलसा",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Alternaria solani",
        "symptoms": [
            "Brown spots with concentric target-like rings on older lower leaves.",
            "Yellow halos surround lesions and leaves may drop.",
            "Stem and fruit lesions can be dark and sunken.",
        ],
        "symptoms_hi": [
            "पुरानी निचली पत्तियों पर लक्ष्य जैसे गोल छल्लों वाले भूरे धब्बे।",
            "घावों के चारों ओर पीला घेरा होता है और पत्तियाँ गिर सकती हैं।",
            "तने और फल के घाव गहरे और धँसे हो सकते हैं।",
        ],
        "treatment": [
            "Remove affected lower leaves and keep foliage off the soil.",
            "Mulch and stake plants; water at the base.",
            "Apply a registered protectant fungicide when early symptoms appear, per local guidance.",
        ],
        "treatment_hi": [
            "प्रभावित निचली पत्तियाँ हटाएँ और पत्तियों को मिट्टी से दूर रखें।",
            "मल्च करें और पौधों को सहारा दें; जड़ों पर पानी दें।",
            "शुरुआती लक्षण दिखने पर स्थानीय सलाह अनुसार पंजीकृत सुरक्षात्मक फफूंदनाशक लगाएँ।",
        ],
        "prevention": [
            "Rotate tomatoes with non-solanaceous crops.",
            "Use resistant varieties and certified seed.",
            "Remove crop debris and volunteer tomato plants.",
        ],
        "prevention_hi": [
            "टमाटर को गैर-सोलनेसी फसलों के साथ बदलें।",
            "प्रतिरोधी किस्में और प्रमाणित बीज उपयोग करें।",
            "फसल अवशेष और स्वयं उगे टमाटर के पौधे हटाएँ।",
        ],
        "seek_help": "If lesions are greasy and spreading fast, suspect late blight and seek urgent advice.",
        "seek_help_hi": "यदि घाव चिकने और तेज़ी से फैल रहे हों, पिछेती झुलसा का संदेह करें और तुरंत सलाह लें।",
    },
    {
        "id": "tomato_late_blight",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Late blight", "disease_hi": "पिछेती झुलसा",
        "category": "Oomycete disease", "category_hi": "ओोमाइसीट रोग",
        "severity": "very_high",
        "pathogen": "Phytophthora infestans",
        "symptoms": [
            "Greasy, water-soaked grey-green lesions on leaves and stems.",
            "White fuzzy growth appears on the underside of lesions in humid weather.",
            "Fruit develops firm brown rot; plants can collapse within days.",
        ],
        "symptoms_hi": [
            "पत्तियों और तनों पर चिकने, पानी जैसे धूसर-हरे घाव।",
            "नम मौसम में घाव के नीचे सफेद रोमिल वृद्धि दिखती है।",
            "फलों में कठोर भूरी सड़न होती है; पौधे कुछ दिनों में गिर सकते हैं।",
        ],
        "treatment": [
            "Remove and destroy infected plants or foliage immediately; do not compost.",
            "Protect remaining plants with a locally recommended late-blight fungicide.",
            "Avoid overhead irrigation and keep working in the plot to a minimum when wet.",
        ],
        "treatment_hi": [
            "संक्रमित पौधे या पत्तियाँ तुरंत हटाकर नष्ट करें; कम्पोस्ट न बनाएँ।",
            "बचे पौधों को स्थानीय सलाह अनुसार पिछेती झुलसा फफूंदनाशक से बचाएँ।",
            "ऊपर से सिंचाई से बचें और गीले समय में खेत में काम कम करें।",
        ],
        "prevention": [
            "Plant resistant varieties and certified transplants.",
            "Increase spacing and remove lower leaves for airflow.",
            "Monitor blight forecasts during cool, wet weather.",
        ],
        "prevention_hi": [
            "प्रतिरोधी किस्में और प्रमाणित पौध लगाएँ।",
            "दूरी बढ़ाएँ और हवा के लिए निचली पत्तियाँ हटाएँ।",
            "ठंडे-नम मौसम में झुलसा पूर्वानुमान देखें।",
        ],
        "seek_help": "Treat this as urgent. Contact a local agriculture officer the same day if late blight is suspected.",
        "seek_help_hi": "इसे आपातकाल मानें। पिछेती झुलसा का संदेह हो तो उसी दिन स्थानीय कृषि अधिकारी से संपर्क करें।",
    },
    {
        "id": "tomato_leaf_mold",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Leaf mold", "disease_hi": "पत्ती फफूंद",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Passalora fulva",
        "symptoms": [
            "Pale yellow patches on the upper leaf surface.",
            "Olive-green to grey velvety mold on the underside of the same patches.",
            "Leaves curl, wither and drop in humid greenhouse conditions.",
        ],
        "symptoms_hi": [
            "पत्ती की ऊपरी सतह पर हल्के पीले धब्बे।",
            "उन्हीं धब्बों के नीचे जैतूनी-हरे से धूसर मखमली फफूंद।",
            "नम ग्रीनहाउस में पत्तियाँ मुड़, सूख और गिर सकती हैं।",
        ],
        "treatment": [
            "Remove affected leaves and lower foliage to improve airflow.",
            "Reduce humidity with ventilation and avoid evening watering.",
            "Use a registered fungicide if conditions favour spread; rotate modes of action.",
        ],
        "treatment_hi": [
            "प्रभावित पत्तियाँ और निचली पत्तियाँ हटाएँ ताकि हवा चले।",
            "हवादारी से नमी घटाएँ और शाम को पानी देने से बचें।",
            "यदि फैलाव के अनुकूल परिस्थिति हो तो पंजीकृत फफूंदनाशक लगाएँ; दवा के प्रकार बदलें।",
        ],
        "prevention": [
            "Grow leaf-mold-resistant tomato varieties.",
            "Keep greenhouse humidity below the level that favours disease.",
            "Space plants and prune lower leaves.",
        ],
        "prevention_hi": [
            "पत्ती फफूंद प्रतिरोधी टमाटर किस्में लगाएँ।",
            "ग्रीनहाउस की नमी रोग के अनुकूल स्तर से नीचे रखें।",
            "पौधों में दूरी रखें और निचली पत्तियाँ छाँटें।",
        ],
        "seek_help": "High humidity makes this disease explode; ask an adviser about ventilation and spray rotation.",
        "seek_help_hi": "अधिक नमी से यह रोग तेज़ी से फैलता है; हवादारी और दवा बदलाव पर सलाह लें।",
    },
    {
        "id": "tomato_septoria_leaf_spot",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Septoria leaf spot", "disease_hi": "सेप्टोरिया पत्ती धब्बा",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Septoria lycopersici",
        "symptoms": [
            "Many small circular spots with grey centres and dark borders.",
            "Spots appear first on lower leaves and spread upward.",
            "Heavy infection causes yellowing, leaf drop and sunscald on fruit.",
        ],
        "symptoms_hi": [
            "धूसर केंद्र और गहरे किनारों वाले कई छोटे गोल धब्बे।",
            "धब्बे पहले निचली पत्तियों पर दिखते हैं और ऊपर फैलते हैं।",
            "गंभीर संक्रमण से पीलापन, पत्ती गिरना और फलों पर धूप-दाह होता है।",
        ],
        "treatment": [
            "Remove infected lower leaves and destroy fallen debris.",
            "Mulch to stop soil splash onto leaves.",
            "Apply a labelled fungicide at first symptoms and repeat per label while conditions remain wet.",
        ],
        "treatment_hi": [
            "संक्रमित निचली पत्तियाँ हटाएँ और गिरा अवशेष नष्ट करें।",
            "मल्च करें ताकि मिट्टी का पानी पत्तियों पर न छिटके।",
            "पहले लक्षण पर पंजीकृत फफूंदनाशक लगाएँ और गीले मौसम में लेबल अनुसार दोहराएँ।",
        ],
        "prevention": [
            "Rotate crops and remove volunteer tomatoes.",
            "Stake plants and water at the base.",
            "Use clean seed and avoid overhead irrigation.",
        ],
        "prevention_hi": [
            "फसल चक्र अपनाएँ और स्वयं उगे टमाटर हटाएँ।",
            "पौधों को सहारा दें और जड़ों पर पानी दें।",
            "स्वच्छ बीज उपयोग करें और ऊपर से सिंचाई से बचें।",
        ],
        "seek_help": "Septoria and early blight can occur together; a clear close-up helps distinguish them.",
        "seek_help_hi": "सेप्टोरिया और अगेती झुलसा साथ हो सकते हैं; नज़दीक की साफ तस्वीर से अंतर पहचानें।",
    },
    {
        "id": "tomato_spider_mites",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Two-spotted spider mite damage", "disease_hi": "दो-धब्बा मकड़ी माइट क्षति",
        "category": "Arthropod pest", "category_hi": "कीट",
        "severity": "moderate",
        "pathogen": "Tetranychus urticae",
        "symptoms": [
            "Fine pale stippling or speckling on leaves, often starting near veins.",
            "Leaves turn yellow, bronze or dry, and fine webbing may appear.",
            "Heavy infestations stunt plants and expose fruit to sunscald.",
        ],
        "symptoms_hi": [
            "पत्तियों पर बारीक हल्के बिंदु, अक्सर शिराओं के पास शुरू होते हैं।",
            "पत्तियाँ पीली, कांस्य या सूखी हो जाती हैं और महीन जाला दिख सकता है।",
            "गंभीर संक्रमण पौधों को छोटा रखता है और फल धूप से जल सकते हैं।",
        ],
        "treatment": [
            "Spray the undersides of leaves with water to reduce mite numbers and dust.",
            "Use insecticidal soap or horticultural oil per label; protect beneficial predatory mites.",
            "For severe infestations, use a locally recommended miticide with a different mode of action; avoid broad-spectrum insecticides.",
        ],
        "treatment_hi": [
            "माइट की संख्या और धूल घटाने के लिए पत्तियों के नीचे पानी का छिड़काव करें।",
            "लेबल अनुसार कीटनाशक साबुन या बागवानी तेल उपयोग करें; लाभकारी शिकारी माइट की रक्षा करें।",
            "गंभीर संक्रमण में स्थानीय सलाह अनुसार भिन्न क्रिया वाला माइटनाशक लगाएँ; व्यापक कीटनाशक से बचें।",
        ],
        "prevention": [
            "Keep plants well watered; drought stress favours mites.",
            "Encourage predatory insects and avoid dusty conditions.",
            "Inspect leaf undersides weekly, especially in hot dry weather.",
        ],
        "prevention_hi": [
            "पौधों को पर्याप्त पानी दें; सूखे का तनाव माइट बढ़ाता है।",
            "शिकारी कीटों को प्रोत्साहित करें और धूल भरी स्थिति से बचें।",
            "गर्म-सूखे मौसम में हर सप्ताह पत्तियों के नीचे जाँच करें।",
        ],
        "seek_help": "Mite damage is often mistaken for a nutrient deficiency; use a hand lens to confirm mites.",
        "seek_help_hi": "माइट क्षति को अक्सर पोषक तत्व की कमी समझ लिया जाता है; हाथ के लेंस से माइट की पुष्टि करें।",
    },
    {
        "id": "tomato_target_spot",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Target spot", "disease_hi": "लक्ष्य धब्बा",
        "category": "Fungal disease", "category_hi": "फंगल रोग",
        "severity": "moderate",
        "pathogen": "Corynespora cassiicola",
        "symptoms": [
            "Brown spots with concentric rings and yellow halos.",
            "Lesions can enlarge and cause leaf yellowing and drop.",
            "Fruit may develop dark, sunken spots.",
        ],
        "symptoms_hi": [
            "गोल छल्लों और पीले घेरों वाले भूरे धब्बे।",
            "घाव बड़े होकर पत्तियों का पीलापन और गिरना हो सकते हैं।",
            "फलों पर गहरे, धँसे धब्बे बन सकते हैं।",
        ],
        "treatment": [
            "Remove infected leaves and fruit; improve airflow around plants.",
            "Apply a registered fungicide when symptoms first appear, following local guidance.",
            "Avoid overhead irrigation and keep foliage dry.",
        ],
        "treatment_hi": [
            "संक्रमित पत्तियाँ और फल हटाएँ; पौधों के आसपास हवा का प्रवाह बढ़ाएँ।",
            "लक्षण दिखते ही स्थानीय सलाह अनुसार पंजीकृत फफूंदनाशक लगाएँ।",
            "ऊपर से सिंचाई से बचें और पत्तियाँ सूखी रखें।",
        ],
        "prevention": [
            "Rotate with non-solanaceous crops.",
            "Stake and prune for airflow.",
            "Remove crop residue and volunteer hosts.",
        ],
        "prevention_hi": [
            "गैर-सोलनेसी फसलों के साथ चक्र अपनाएँ।",
            "हवा के लिए सहारा दें और छँटाई करें।",
            "फसल अवशेष और स्वयं उगे मेज़बान पौधे हटाएँ।",
        ],
        "seek_help": "Target spot resembles early blight; ask an adviser if lesions are spreading despite treatment.",
        "seek_help_hi": "लक्ष्य धब्बा अगेती झुलसा जैसा है; उपचार के बाद भी फैले तो सलाह लें।",
    },
    {
        "id": "tomato_yellow_leaf_curl_virus",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Tomato yellow leaf curl virus", "disease_hi": "टमाटर पीला पत्ती मरोड़ वायरस",
        "category": "Viral disease", "category_hi": "वायरस रोग",
        "severity": "very_high",
        "pathogen": "Tomato yellow leaf curl virus (whitefly-transmitted)",
        "symptoms": [
            "Upward curling and yellowing of leaf margins, especially new growth.",
            "Plants are stunted with short internodes and reduced fruit set.",
            "Flowers may drop and fruit remains small.",
        ],
        "symptoms_hi": [
            "पत्तियों के किनारे ऊपर की ओर मुड़ना और पीलापन, विशेषकर नई बढ़वार में।",
            "पौधे छोटे रह जाते हैं, गाँठें छोटी और फल कम बनते हैं।",
            "फूल गिर सकते हैं और फल छोटे रह जाते हैं।",
        ],
        "treatment": [
            "There is no cure for the virus. Remove and destroy infected plants to reduce spread.",
            "Manage the whitefly vector with yellow sticky traps, netting and locally recommended insecticides.",
            "Do not take cuttings from infected plants.",
        ],
        "treatment_hi": [
            "वायरस का इलाज नहीं है। फैलाव घटाने के लिए संक्रमित पौधे हटाकर नष्ट करें।",
            "पीले चिपचिपे ट्रैप, जाली और स्थानीय सलाह अनुसार कीटनाशक से सफेद मक्खी प्रबंधित करें।",
            "संक्रमित पौधों से कलम न लें।",
        ],
        "prevention": [
            "Plant TYLCV-resistant tomato varieties.",
            "Use insect-proof nursery netting and certified transplants.",
            "Remove weeds that harbour whiteflies and avoid planting next to infected crops.",
        ],
        "prevention_hi": [
            "TYLCV प्रतिरोधी टमाटर किस्में लगाएँ।",
            "नर्सरी में कीट-रोधी जाली और प्रमाणित पौध उपयोग करें।",
            "सफेद मक्खी को शरण देने वाले खरपतवार हटाएँ और संक्रमित फसलों के पास न लगाएँ।",
        ],
        "seek_help": "Viral symptoms can be confused with herbicide injury; confirm with a plant pathologist.",
        "seek_help_hi": "वायरस के लक्षण शाकनाशी क्षति जैसे लग सकते हैं; पादप रोग विशेषज्ञ से पुष्टि कराएँ।",
    },
    {
        "id": "tomato_mosaic_virus",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Tomato mosaic virus", "disease_hi": "टमाटर मोज़ेक वायरस",
        "category": "Viral disease", "category_hi": "वायरस रोग",
        "severity": "high",
        "pathogen": "Tomato mosaic virus (contact-transmitted)",
        "symptoms": [
            "Light and dark green mosaic mottling on leaves.",
            "Leaves may pucker, narrow or distort; plants can be stunted.",
            "Fruit may show internal browning or uneven ripening.",
        ],
        "symptoms_hi": [
            "पत्तियों पर हल्के और गहरे हरे रंग की मोज़ेक धारियाँ।",
            "पत्तियाँ सिकुड़, पतली या विकृत हो सकती हैं; पौधे छोटे रह सकते हैं।",
            "फलों में अंदरूनी भूरापन या असमान पकना दिख सकता है।",
        ],
        "treatment": [
            "There is no chemical cure. Remove and destroy infected plants.",
            "Do not save seed from infected plants.",
            "Disinfect tools, gloves and hands; avoid tobacco contact near plants.",
        ],
        "treatment_hi": [
            "रासायनिक इलाज नहीं है। संक्रमित पौधे हटाकर नष्ट करें।",
            "संक्रमित पौधों से बीज न सहेजें।",
            "औज़ार, दस्ताने और हाथ कीटाणुरहित करें; पौधों के पास तंबाकू के संपर्क से बचें।",
        ],
        "prevention": [
            "Use certified virus-free seed and transplants.",
            "Wash hands and disinfect tools before handling healthy plants.",
            "Control weeds and avoid smoking while working in the crop.",
        ],
        "prevention_hi": [
            "प्रमाणित वायरस-मुक्त बीज और पौध उपयोग करें।",
            "स्वस्थ पौधों को छूने से पहले हाथ धोएँ और औज़ार कीटाणुरहित करें।",
            "खरपतवार नियंत्रित करें और फसल में काम करते समय धूम्रपान से बचें।",
        ],
        "seek_help": "Mosaic viruses are easily spread by hands and tools; strict hygiene is essential.",
        "seek_help_hi": "मोज़ेक वायरस हाथ और औज़ार से आसानी से फैलते हैं; सख्त स्वच्छता ज़रूरी है।",
    },
    {
        "id": "tomato_healthy",
        "crop": "Tomato", "crop_hi": "टमाटर",
        "disease": "Healthy tomato leaf", "disease_hi": "स्वस्थ टमाटर की पत्ती",
        "category": "Healthy", "category_hi": "स्वस्थ",
        "severity": "none",
        "pathogen": "",
        "symptoms": [
            "Leaves are even green with clean margins and no spots.",
            "No mosaic mottling, powdery growth, curling or webbing is visible.",
        ],
        "symptoms_hi": [
            "पत्तियाँ समान हरी, किनारे साफ और कोई धब्बा नहीं।",
            "कोई मोज़ेक धारी, पाउडर, मुड़ाव या जाला नहीं दिखता।",
        ],
        "treatment": [
            "No treatment is needed based on this image.",
            "Continue staking, watering and balanced feeding.",
        ],
        "treatment_hi": [
            "इस तस्वीर के आधार पर उपचार की आवश्यकता नहीं।",
            "सहारा देना, सिंचाई और संतुलित खाद जारी रखें।",
        ],
        "prevention": [
            "Water at the base and keep foliage dry.",
            "Mulch to prevent soil splash.",
            "Scout the lower canopy weekly for early spots.",
        ],
        "prevention_hi": [
            "जड़ों पर पानी दें और पत्तियाँ सूखी रखें।",
            "मिट्टी के छींटों से बचने के लिए मल्च करें।",
            "शुरुआती धब्बों के लिए हर सप्ताह निचली पत्तियों की निगरानी करें।",
        ],
        "seek_help": "Healthy leaves do not guarantee healthy fruit; inspect ripening fruit too.",
        "seek_help_hi": "स्वस्थ पत्तियाँ स्वस्थ फल की गारंटी नहीं; पकते फलों की भी जाँच करें।",
    },
]


def main() -> None:
    classes = json.loads((ROOT / "model" / "classes.json").read_text(encoding="utf-8"))
    expected = {c["id"] for c in classes if c.get("supported", True)}
    actual = {e["id"] for e in ENTRIES}
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        raise SystemExit(f"Knowledge base mismatch. Missing={missing} Extra={extra}")

    for entry in ENTRIES:
        entry["healthy"] = entry["category"] == "Healthy"
        for key in ("symptoms", "treatment", "prevention"):
            if not entry.get(key) or not entry.get(f"{key}_hi"):
                raise SystemExit(f"{entry['id']} is missing {key} content")
        if len(entry["symptoms"]) != len(entry["symptoms_hi"]):
            raise SystemExit(f"{entry['id']} has mismatched symptom translations")

    payload = {
        "version": "1.0.0",
        "last_reviewed": "2026-11-30",
        "disclaimer": (
            "This knowledge base is general educational guidance, not a diagnosis or "
            "a substitute for a licensed agronomist. Pesticide use must follow the "
            "product label and local regulations."
        ),
        "diseases": ENTRIES,
    }
    output = ROOT / "data" / "knowledge_base.json"
    output.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(ENTRIES)} entries to {output}")


if __name__ == "__main__":
    main()
