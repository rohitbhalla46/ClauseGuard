"""Regional language support: Explanations in Simpler English, Hindi (हिन्दी), and Punjabi (ਪੰਜਾਬੀ)."""
import re

LANG_NAMES = {
    "en": "Original English",
    "en_simple": "Simpler English",
    "hi": "हिन्दी (Hindi)",
    "pa": "ਪੰਜਾਬੀ (Punjabi)"
}

# Pre-compiled high-quality translations for all ClauseGuard risk rules
RULE_TRANSLATIONS = {
    "unfilled_placeholders": {
        "en_simple": {
            "title": "Unfilled blanks or template placeholders",
            "why": "This contract is an incomplete draft template full of blank brackets or lines.",
            "ask": "Fill in all party names, rent, dates, and property details before signing.",
            "fix": "Replace all bracketed placeholders with finalized agreed details.",
            "question": "Could we fill in all bracketed blanks and party details before signing?",
            "counter": "All placeholders shall be replaced with agreed final operational terms prior to execution."
        },
        "hi": {
            "title": "अपूर्ण खाली स्थान / प्रारूप टेम्पलेट",
            "why": "इस दस्तावेज़ में खाली स्थान या कोष्ठक ([...]) हैं। यह केवल एक खाली प्रारूप है और इसे इस स्थिति में हस्ताक्षरित नहीं किया जा सकता।",
            "ask": "हस्ताक्षर करने से पहले सभी नाम, पते, तारीखें और किराए की राशि भरें।",
            "fix": "सभी कोष्ठक और रिक्त स्थानों को अंतिम सहमत विवरण से बदलें।",
            "question": "क्या हम हस्ताक्षर करने से पहले सभी रिक्त स्थानों और पक्षकारों के विवरण को अंतिम रूप देकर भर सकते हैं?",
            "counter": "हस्ताक्षर से पहले सभी रिक्त स्थानों और कोष्ठकों को अंतिम सहमत शर्तों से भरा जाएगा।"
        },
        "pa": {
            "title": "ਅਧੂਰੀਆਂ ਖਾਲੀ ਥਾਵਾਂ / ਟੈਮਪਲੇਟ ਪਲੇਸਹੋਲਡਰ",
            "why": "ਇਸ ਦਸਤਾਵੇਜ਼ ਵਿੱਚ ਖਾਲੀ ਥਾਵਾਂ ਜਾਂ ਬਰੈਕਟਾਂ ([...]) ਹਨ। ਇਹ ਸਿਰਫ਼ ਇੱਕ ਖਾਲੀ ਫਾਰਮੈਟ ਹੈ ਅਤੇ ਇਸ 'ਤੇ ਦਸਤਖ਼ਤ ਨਹੀਂ ਕੀਤੇ ਜਾ ਸਕਦੇ।",
            "ask": "ਦਸਤਖ਼ਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਸਾਰੇ ਨਾਮ, ਪਤੇ, ਤਾਰੀਖਾਂ ਅਤੇ ਕਿਰਾਏ ਦੀ ਰਕਮ ਭਰੋ।",
            "fix": "ਸਾਰੀਆਂ ਬਰੈਕਟਾਂ ਅਤੇ ਖਾਲੀ ਲਾਈਨਾਂ ਨੂੰ ਅੰਤਿਮ ਵੇਰਵਿਆਂ ਨਾਲ ਭਰੋ।",
            "question": "ਕੀ ਅਸੀਂ ਦਸਤਖ਼ਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਸਾਰੀਆਂ ਖਾਲੀ ਥਾਵਾਂ ਅਤੇ ਵੇਰਵੇ ਭਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਦਸਤਖ਼ਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਸਾਰੀਆਂ ਖਾਲੀ ਥਾਵਾਂ ਨੂੰ ਅੰਤਿਮ ਸਹਿਮਤ ਸ਼ਰਤਾਂ ਨਾਲ ਭਰਿਆ ਜਾਵੇਗਾ।"
        }
    },
    "unlimited_liability": {
        "en_simple": {
            "title": "No limit on what you could owe",
            "why": "If something goes wrong, you could be made to pay for all losses with no upper limit.",
            "ask": "Cap the maximum amount you could owe at what you are paid under this contract.",
            "fix": "The total liability of either party shall not exceed the total fees paid under this agreement in the past 12 months.",
            "question": "Could we align the liability cap with standard commercial norms, capped at the fees paid in the past 12 months?",
            "counter": "Each party's total liability under this agreement shall not exceed the total amount paid or payable in the preceding twelve (12) months."
        },
        "hi": {
            "title": "असीमित देनदारी (Unlimited Liability)",
            "why": "यदि कोई नुकसान होता है, तो आपसे असीमित पैसों की मांग की जा सकती है। एक गलती आपकी पूरी कमाई से अधिक महंगी पड़ सकती है।",
            "ask": "अपनी देनदारी की एक अधिकतम सीमा (Cap) तय करवाएं, जो आपको मिले पैसों से अधिक न हो।",
            "fix": "किसी भी पक्ष की कुल देनदारी पिछले 12 महीनों में दिए गए कुल भुगतान से अधिक नहीं होगी।",
            "question": "क्या हम देनदारी की सीमा को सामान्य व्यावसायिक मानकों के अनुसार पिछले 12 महीनों में दिए गए शुल्क तक सीमित कर सकते हैं?",
            "counter": "इस समझौते के तहत किसी भी पक्ष की कुल देनदारी पिछले 12 महीनों में भुगतान की गई कुल राशि से अधिक नहीं होगी।"
        },
        "pa": {
            "title": "ਬੇਹਿਸਾਬ ਦੇਣਦਾਰੀ (Unlimited Liability)",
            "why": "ਜੇ ਕੋਈ ਨੁਕਸਾਨ ਹੁੰਦਾ ਹੈ, ਤਾਂ ਤੁਹਾਡੇ ਤੋਂ ਬਿਨਾਂ ਕਿਸੇ ਸੀਮਾ ਦੇ ਪੈਸੇ ਮੰਗੇ ਜਾ ਸਕਦੇ ਹਨ।",
            "ask": "ਆਪਣੀ ਦੇਣਦਾਰੀ ਦੀ ਇੱਕ ਵੱਧ ਤੋਂ ਵੱਧ ਹੱਦ ਤੈਅ ਕਰਵਾਓ, ਜੋ ਇਸ ਸਮਝੌਤੇ ਤਹਿਤ ਮਿਲੀ ਰਕਮ ਦੇ ਬਰਾਬਰ ਹੋਵੇ।",
            "fix": "ਕਿਸੇ ਵੀ ਧਿਰ ਦੀ ਕੁੱਲ ਦੇਣਦਾਰੀ ਪਿਛਲੇ 12 ਮਹੀਨਿਆਂ ਦੌਰਾਨ ਅਦਾ ਕੀਤੀ ਗਈ ਕੁੱਲ ਫੀਸ ਤੋਂ ਵੱਧ ਨਹੀਂ ਹੋਵੇਗੀ।",
            "question": "ਕੀ ਅਸੀਂ ਦੇਣਦਾਰੀ ਦੀ ਹੱਦ ਨੂੰ ਪਿਛਲੇ 12 ਮਹੀਨਿਆਂ ਦੀ ਫੀਸ ਤੱਕ ਸੀਮਤ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਇਸ ਸਮਝੌਤੇ ਅਧੀਨ ਕਿਸੇ ਵੀ ਧਿਰ ਦੀ ਕੁੱਲ ਦੇਣਦਾਰੀ ਪਿਛਲੇ 12 ਮਹੀਨਿਆਂ ਦੀ ਕੁੱਲ ਫੀਸ ਤੋਂ ਵੱਧ ਨਹੀਂ ਹੋਵੇਗੀ।"
        }
    },
    "broad_indemnity": {
        "en_simple": {
            "title": "Very broad promise to cover losses",
            "why": "You are promising to pay for the other side's legal claims and losses, even ones you did not directly cause.",
            "ask": "Only pay for losses caused directly by your own proven mistakes.",
            "fix": "Each side only pays for third-party claims caused directly by their own breach or negligence.",
            "question": "Could we clarify the indemnity clause so it applies strictly to third-party claims arising from proven direct breaches or negligence?",
            "counter": "Each party shall indemnify the other only for third-party claims arising directly from its own proven material breach of this agreement or gross negligence."
        },
        "hi": {
            "title": "अति-विस्तृत क्षतिपूर्ति (Broad Indemnity)",
            "why": "आप दूसरे पक्ष के हर तरह के नुकसान और मुकदमों का खर्च उठाने का वादा कर रहे हैं, चाहे वह आपकी गलती से न हुआ हो।",
            "ask": "क्षतिपूर्ति को केवल अपनी साबित हुई गलती या लापरवाही तक ही सीमित करवाएं।",
            "fix": "प्रत्येक पक्ष केवल अपनी प्रत्यक्ष लापरवाही या उल्लंघन से होने वाले तीसरे पक्ष के दावों की भरपाई करेगा।",
            "question": "क्या हम क्षतिपूर्ति धारा को स्पष्ट कर सकते हैं ताकि यह केवल साबित हुई प्रत्यक्ष लापरवाही या उल्लंघन तक ही सीमित रहे?",
            "counter": "प्रत्येक पक्ष केवल अपने स्वयं के साबित गंभीर उल्लंघन या प्रत्यक्ष लापरवाही से उत्पन्न होने वाले दावों के लिए क्षतिपूर्ति करेगा।"
        },
        "pa": {
            "title": "ਬਹੁਤ ਵੱਡੀ ਹਰਜਾਨਾ ਦੇਣਦਾਰੀ (Broad Indemnity)",
            "why": "ਤੁਸੀਂ ਦੂਜੀ ਧਿਰ ਦੇ ਹਰ ਨੁਕਸਾਨ ਦੀ ਭਰਪਾਈ ਕਰਨ ਦਾ ਵਾਅਦਾ ਕਰ ਰਹੇ ਹੋ, ਭਾਵੇਂ ਉਹ ਤੁਹਾਡੀ ਗਲਤੀ ਨਾ ਵੀ ਹੋਵੇ।",
            "ask": "ਹਰਜਾਨੇ ਨੂੰ ਸਿਰਫ਼ ਆਪਣੀ ਸਾਬਤ ਹੋਈ ਗਲਤੀ ਤੱਕ ਹੀ ਸੀਮਤ ਰੱਖੋ।",
            "fix": "ਹਰ ਧਿਰ ਸਿਰਫ਼ ਆਪਣੀ ਸਿੱਧੀ ਲਾਪਰਵਾਹੀ ਕਾਰਨ ਹੋਏ ਨੁਕਸਾਨ ਦਾ ਹਰਜਾਨਾ ਦੇਵੇਗੀ।",
            "question": "ਕੀ ਅਸੀਂ ਹਰਜਾਨਾ ਧਾਰਾ ਨੂੰ ਸਿਰਫ਼ ਸਿੱਧੀ ਲਾਪਰਵਾਹੀ ਜਾਂ ਉਲੰਘਣਾ ਤੱਕ ਹੀ ਸੀਮਤ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਹਰ ਧਿਰ ਸਿਰਫ਼ ਆਪਣੀ ਸਾਬਤ ਹੋਈ ਗੰਭੀਰ ਲਾਪਰਵਾਹੀ ਜਾਂ ਉਲੰਘਣਾ ਕਾਰਨ ਹੋਏ ਨੁਕਸਾਨ ਦੀ ਭਰਪਾਈ ਕਰੇਗੀ।"
        }
    },
    "auto_renew": {
        "en_simple": {
            "title": "Renews on its own without asking you",
            "why": "If you forget to send a cancellation letter by the deadline, you are stuck for another full term.",
            "ask": "Remove automatic renewal, or require a written reminder 30 days before renewal.",
            "fix": "This contract renews only if both sides agree in writing. The other party will send a reminder 30 days before the end date.",
            "question": "Could we either make renewal require written consent, or ensure a written reminder is sent 30 days before the renewal date?",
            "counter": "This agreement shall renew only upon the mutual written agreement of both parties prior to the expiration date."
        },
        "hi": {
            "title": "अपने आप नवीनीकरण (Auto-Renewal)",
            "why": "यदि आप समय पर नोटिस देना भूल गए, तो अनुबंध अगले पूरे साल या अवधि के लिए अपने आप बढ़ जाएगा।",
            "ask": "ऑटो-रिन्यूअल हटाएं या नवीनीकरण से 30 दिन पहले लिखित सूचना अनिवार्य करवाएं।",
            "fix": "यह समझौता केवल दोनों पक्षों की लिखित सहमति से ही आगे बढ़ेगा। समाप्ति से 30 दिन पहले लिखित सूचना देना अनिवार्य होगा।",
            "question": "क्या हम नवीनीकरण के लिए दोनों पक्षों की लिखित सहमति अनिवार्य कर सकते हैं, या 30 दिन पहले लिखित सूचना का नियम रख सकते हैं?",
            "counter": "यह समझौता समाप्ति से पहले दोनों पक्षों की पारस्परिक लिखित सहमति होने पर ही नवीनीकृत होगा।"
        },
        "pa": {
            "title": "ਆਪਣੇ ਆਪ ਨਵਿਆਉਣਾ (Auto-Renewal)",
            "why": "ਜੇ ਤੁਸੀਂ ਸਮੇਂ ਸਿਰ ਰੱਦ ਕਰਨ ਦਾ ਨੋਟਿਸ ਨਾ ਦਿੱਤਾ, ਤਾਂ ਸਮਝੌਤਾ ਅਗਲੇ ਪੂਰੇ ਸਮੇਂ ਲਈ ਆਪਣੇ ਆਪ ਵਧ ਜਾਵੇਗਾ।",
            "ask": "ਆਟੋ-ਰਿਨਿਊਅਲ ਹਟਾਓ ਜਾਂ ਮਿਆਦ ਖ਼ਤਮ ਹੋਣ ਤੋਂ 30 ਦਿਨ ਪਹਿਲਾਂ ਲਿਖਤੀ ਯਾਦ-ਪੱਤਰ ਦੀ ਮੰਗ ਕਰੋ।",
            "fix": "ਇਹ ਸਮਝੌਤਾ ਸਿਰਫ਼ ਦੋਵਾਂ ਧਿਰਾਂ ਦੀ ਲਿਖਤੀ ਸਹਿਮਤੀ ਨਾਲ ਹੀ ਵਧੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਸਮਝੌਤਾ ਵਧਾਉਣ ਲਈ ਲਿਖਤੀ ਸਹਿਮਤੀ ਲਾਜ਼ਮੀ ਕਰ ਸਕਦੇ ਹਾਂ, ਜਾਂ 30 ਦਿਨ ਪਹਿਲਾਂ ਨੋਟਿਸ ਦੀ ਸ਼ਰਤ ਰੱਖ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਇਹ ਸਮਝੌਤਾ ਮਿਆਦ ਪੁੱਗਣ ਤੋਂ ਪਹਿਲਾਂ ਦੋਵਾਂ ਧਿਰਾਂ ਦੀ ਆਪਸੀ ਲਿਖਤੀ ਸਹਿਮਤੀ ਨਾਲ ਹੀ ਅੱਗੇ ਵਧੇਗਾ।"
        }
    },
    "unilateral_termination": {
        "en_simple": {
            "title": "Only the other side can end the contract",
            "why": "The other side can cancel whenever they like, but you cannot easily walk away.",
            "ask": "Make termination fair: either side should be able to end it with the same 30 days notice.",
            "fix": "Either party may terminate this agreement by giving thirty (30) days' written notice to the other party.",
            "question": "Could we make the right to terminate mutual, with the same notice period applying to both parties?",
            "counter": "Either party may terminate this agreement at any time by giving thirty (30) days' prior written notice to the other party."
        },
        "hi": {
            "title": "केवल एक पक्ष समाप्त कर सकता है (One-Sided Termination)",
            "why": "कंपनी या मकान मालिक जब चाहे अनुबंध समाप्त कर सकता है, लेकिन आपको यह अधिकार नहीं है।",
            "ask": "समाप्ति का अधिकार दोनों पक्षों के लिए समान और 30 दिन के लिखित नोटिस के साथ रखें।",
            "fix": "कोई भी पक्ष 30 दिनों का पूर्व लिखित नोटिस देकर इस अनुबंध को समाप्त कर सकता है।",
            "question": "क्या हम अनुबंध समाप्त करने का अधिकार दोनों पक्षों के लिए समान और 30 दिन के पूर्व नोटिस के साथ रख सकते हैं?",
            "counter": "कोई भी पक्ष दूसरे पक्ष को तीस (30) दिनों का पूर्व लिखित नोटिस देकर इस समझौते को समाप्त कर सकता है।"
        },
        "pa": {
            "title": "ਸਿਰਫ਼ ਇੱਕ ਧਿਰ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ",
            "why": "ਦੂਜੀ ਧਿਰ ਜਦੋਂ ਚਾਹੇ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ, ਪਰ ਤੁਹਾਨੂੰ ਇਹ ਹੱਕ ਨਹੀਂ ਹੈ। ਤੁਹਾਡਾ ਕੰਮ ਜਾਂ ਘਰ ਅਚਾਨਕ ਖੁੱਸ ਸਕਦਾ ਹੈ।",
            "ask": "ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰਨ ਦਾ ਹੱਕ ਦੋਵਾਂ ਧਿਰਾਂ ਲਈ ਬਰਾਬਰ 30 ਦਿਨਾਂ ਦੇ ਲਿਖਤੀ ਨੋਟਿਸ ਨਾਲ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ।",
            "fix": "ਕੋਈ ਵੀ ਧਿਰ 30 ਦਿਨਾਂ ਦਾ ਅਗਾਊਂ ਲਿਖਤੀ ਨੋਟਿਸ ਦੇ ਕੇ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ।",
            "question": "ਕੀ ਅਸੀਂ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰਨ ਦਾ ਹੱਕ ਦੋਵਾਂ ਧਿਰਾਂ ਲਈ ਬਰਾਬਰ 30 ਦਿਨਾਂ ਦੇ ਨੋਟਿਸ ਨਾਲ ਰੱਖ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਕੋਈ ਵੀ ਧਿਰ ਦੂਜੀ ਧਿਰ ਨੂੰ ਤੀਹ (30) ਦਿਨਾਂ ਦਾ ਅਗਾਊਂ ਲਿਖਤੀ ਨੋਟਿਸ ਦੇ ਕੇ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ।"
        }
    },
    "unilateral_change": {
        "en_simple": {
            "title": "They can change the rules without your consent",
            "why": "The other side can rewrite the terms after you sign.",
            "ask": "Allow changes only when both sides agree in writing.",
            "fix": "No change to this contract is valid unless signed in writing by both parties.",
            "question": "Could we ensure that any amendment to this agreement requires written consent signed by both parties?",
            "counter": "No change, amendment, or variation to this agreement shall be valid unless agreed in writing and signed by authorized representatives of both parties."
        },
        "hi": {
            "title": "आपकी सहमति के बिना शर्तें बदलना",
            "why": "हस्ताक्षर के बाद दूसरा पक्ष कभी भी नियम और शर्तें अपने अनुसार बदल सकता है।",
            "ask": "शर्तों में बदलाव केवल दोनों पक्षों की लिखित सहमति से ही संभव हो।",
            "fix": "इस अनुबंध में कोई भी संशोधन तब तक मान्य नहीं होगा जब तक कि दोनों पक्ष लिखित में हस्ताक्षर न करें।",
            "question": "क्या हम यह सुनिश्चित कर सकते हैं कि किसी भी शर्त में संशोधन के लिए दोनों पक्षों के लिखित हस्ताक्षर अनिवार्य हों?",
            "counter": "इस समझौते में कोई भी संशोधन या बदलाव तब तक मान्य नहीं होगा जब तक कि दोनों पक्षों के अधिकृत प्रतिनिधियों द्वारा लिखित हस्ताक्षर न किए जाएं।"
        },
        "pa": {
            "title": "ਤੁਹਾਡੀ ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਿਨਾਂ ਸ਼ਰਤਾਂ ਬਦਲਣਾ",
            "why": "ਦਸਤਖ਼ਤ ਕਰਨ ਤੋਂ ਬਾਅਦ ਦੂਜੀ ਧਿਰ ਆਪਣੀ ਮਰਜ਼ੀ ਨਾਲ ਸ਼ਰਤਾਂ ਬਦਲ ਸਕਦੀ ਹੈ।",
            "ask": "ਬਦਲਾਅ ਸਿਰਫ਼ ਦੋਵਾਂ ਧਿਰਾਂ ਦੇ ਲਿਖਤੀ ਸਮਝੌਤੇ ਨਾਲ ਹੀ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ।",
            "fix": "ਕੋਈ ਵੀ ਬਦਲਾਅ ਉਦੋਂ ਤੱਕ ਲਾਗੂ ਨਹੀਂ ਹੋਵੇਗਾ ਜਦੋਂ ਤੱਕ ਦੋਵੇਂ ਧਿਰਾਂ ਲਿਖਤੀ ਰੂਪ ਵਿੱਚ ਸਹਿਮਤ ਨਾ ਹੋਣ।",
            "question": "ਕੀ ਅਸੀਂ ਇਹ ਯਕੀਨੀ ਬਣਾ ਸਕਦੇ ਹਾਂ ਕਿ ਕਿਸੇ ਵੀ ਸ਼ਰਤ ਵਿੱਚ ਬਦਲਾਅ ਲਈ ਦੋਵਾਂ ਧਿਰਾਂ ਦੇ ਲਿਖਤੀ ਦਸਤਖ਼ਤ ਲਾਜ਼ਮੀ ਹੋਣਗੇ?",
            "counter": "ਇਸ ਸਮਝੌਤੇ ਵਿੱਚ ਕੋਈ ਵੀ ਸੋਧ ਜਾਂ ਬਦਲਾਅ ਉਦੋਂ ਤੱਕ ਲਾਗੂ ਨਹੀਂ ਹੋਵੇਗਾ ਜਦੋਂ ਤੱਕ ਦੋਵੇਂ ਧਿਰਾਂ ਲਿਖਤੀ ਰੂਪ ਵਿੱਚ ਦਸਤਖ਼ਤ ਨਾ ਕਰਨ।"
        }
    },
    "non_compete": {
        "en_simple": {
            "title": "Restriction on working for competitors",
            "why": "You may be blocked from working in your own industry after this contract ends.",
            "ask": "Remove the post-contract non-compete, or limit it to 3 months for direct local competitors.",
            "fix": "The non-compete restriction shall apply only while actively working under this contract, not after it ends.",
            "question": "Could we limit the non-compete restriction strictly to the duration of our engagement, and remove post-termination restrictions?",
            "counter": "The restriction on working for competitors shall apply only during the active term of this agreement and shall terminate upon separation."
        },
        "hi": {
            "title": "प्रतियोगी कंपनियों में काम पर रोक (Non-Compete)",
            "why": "काम या नौकरी छोड़ने के बाद आपको अपने ही क्षेत्र में काम करने से रोका जा सकता है। भारतीय कानून (धारा 27) के तहत यह अमान्य है।",
            "ask": "नौकरी छोड़ने के बाद का नॉन-कंपीट प्रतिबंध पूरी तरह हटवाएं।",
            "fix": "प्रतियोगी कंपनियों में काम न करने का प्रतिबंध केवल अनुबंध की सक्रिय अवधि तक ही लागू होगा, नौकरी छोड़ने के बाद नहीं।",
            "question": "भारतीय अनुबंध अधिनियम की धारा 27 के तहत क्या हम गैर-प्रतिस्पर्धा रोक को केवल अनुबंध की अवधि तक सीमित रख सकते हैं?",
            "counter": "प्रतिस्पर्धियों के लिए काम न करने का प्रतिबंध केवल इस समझौते की सक्रिय अवधि के दौरान लागू होगा और समाप्ति पर स्वतः समाप्त हो जाएगा।"
        },
        "pa": {
            "title": "ਕੰਪੀਟੀਟਰ ਕੋਲ ਕੰਮ ਕਰਨ 'ਤੇ ਰੋਕ (Non-Compete)",
            "why": "ਨੌਕਰੀ ਜਾਂ ਕੰਮ ਛੱਡਣ ਤੋਂ ਬਾਅਦ ਤੁਹਾਨੂੰ ਆਪਣੇ ਹੀ ਖੇਤਰ ਵਿੱਚ ਕੰਮ ਕਰਨ ਤੋਂ ਰੋਕਿਆ ਜਾ ਸਕਦਾ ਹੈ।",
            "ask": "ਕੰਮ ਛੱਡਣ ਤੋਂ ਬਾਅਦ ਦੀ ਪਾਬੰਦੀ ਬਿਲਕੁਲ ਹਟਾਓ।",
            "fix": "ਕੰਪੀਟੀਟਰ ਕੋਲ ਕੰਮ ਨਾ ਕਰਨ ਦੀ ਪਾਬੰਦੀ ਸਿਰਫ਼ ਕੰਮ ਦੌਰਾਨ ਹੀ ਲਾਗੂ ਹੋਵੇਗੀ, ਕੰਮ ਖ਼ਤਮ ਹੋਣ ਤੋਂ ਬਾਅਦ ਨਹੀਂ।",
            "question": "ਭਾਰਤੀ ਕਾਨੂੰਨ (ਧਾਰਾ 27) ਅਧੀਨ ਕੀ ਅਸੀਂ ਮੁਕਾਬਲੇਬਾਜ਼ ਕੋਲ ਕੰਮ ਕਰਨ ਦੀ ਪਾਬੰਦੀ ਨੂੰ ਸਿਰਫ਼ ਕੰਮ ਦੌਰਾਨ ਹੀ ਰੱਖ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਮੁਕਾਬਲੇਬਾਜ਼ਾਂ ਲਈ ਕੰਮ ਨਾ ਕਰਨ ਦੀ ਪਾਬੰਦੀ ਸਿਰਫ਼ ਇਸ ਸਮਝੌਤੇ ਦੇ ਕੰਮ ਦੌਰਾਨ ਹੀ ਲਾਗੂ ਹੋਵੇਗੀ ਅਤੇ ਕੰਮ ਖ਼ਤਮ ਹੋਣ 'ਤੇ ਹਟ ਜਾਵੇਗੀ।"
        }
    },
    "ip_broad": {
        "en_simple": {
            "title": "Client takes ownership of all previous work and tools",
            "why": "The contract forces you to assign past inventions, pre-existing code, tools, and background IP.",
            "ask": "Clarify that the client only owns custom work made specifically for this paid project.",
            "fix": "The Freelancer retains ownership of all pre-existing tools and libraries; Client receives ownership solely of custom deliverables.",
            "question": "Could we clarify the IP clause so you own custom deliverables while I retain my background tools and frameworks?",
            "counter": "The Contractor retains all rights to pre-existing tools, libraries, and background IP. Client owns custom deliverables upon final payment."
        },
        "hi": {
            "title": "क्लाइंट आपके पुराने टूल्स और कोड का भी मालिकाना हक ले रहा है",
            "why": "यह धारा आपकी पुरानी बौद्धिक संपदा (IP), लाइब्रेरीज़ और पहले से बने टूल्स का मालिकाना हक भी क्लाइंट को सौंपने के लिए कहती है।",
            "ask": "स्पष्ट करवाएं कि क्लाइंट को केवल इस प्रोजेक्ट के लिए बने नए काम का अधिकार मिले, आपकी पुरानी लाइब्रेरी का नहीं।",
            "fix": "फ्रीलांसर अपने पूर्व-मौजूदा टूल्स और फ्रेमवर्क का स्वामित्व बनाए रखेगा; क्लाइंट को केवल कस्टम डिलिवरेबल्स का अधिकार मिलेगा।",
            "question": "क्या हम स्पष्ट कर सकते हैं कि क्लाइंट को केवल नए बने प्रोजेक्ट का हक मिले, जबकि पुराने टूल्स और फ्रेमवर्क मेरे पास सुरक्षित रहें?",
            "counter": "ठेकेदार अपने पूर्व-मौजूदा टूल्स और कोड का पूर्ण स्वामी रहेगा। क्लाइंट को पूरे भुगतान के बाद केवल कस्टम कार्य का अधिकार मिलेगा।"
        },
        "pa": {
            "title": "ਕਲਾਇੰਟ ਤੁਹਾਡੇ ਪੁਰਾਣੇ ਟੂਲਜ਼ ਅਤੇ ਕੋਡ ਦਾ ਮਾਲਕੀ ਹੱਕ ਵੀ ਖੋਹ ਰਿਹਾ ਹੈ",
            "why": "ਸਮਝੌਤੇ ਅਨੁਸਾਰ ਤੁਹਾਡੇ ਪੁਰਾਣੇ ਟੂਲ, ਕੋਡ ਅਤੇ ਫਰੇਮਵਰਕ ਵੀ ਕਲਾਇੰਟ ਦੀ ਜਾਇਦਾਦ ਬਣ ਜਾਣਗੇ।",
            "ask": "ਇਹ ਸਾਫ਼ ਕਰੋ ਕਿ ਕਲਾਇੰਟ ਨੂੰ ਸਿਰਫ਼ ਨਵੇਂ ਕੰਮ ਦਾ ਹੱਕ ਮਿਲੇਗਾ, ਤੁਹਾਡੇ ਪੁਰਾਣੇ ਟੂਲਜ਼ ਤੁਹਾਡੇ ਹੀ ਰਹਿਣਗੇ।",
            "fix": "ਫ੍ਰੀਲਾਂਸਰ ਆਪਣੇ ਪੁਰਾਣੇ ਟੂਲਜ਼ ਅਤੇ ਕੋਡ ਲਾਇਬ੍ਰੇਰੀਆਂ ਦਾ ਮਾਲਕ ਰਹੇਗਾ; ਕਲਾਇੰਟ ਨੂੰ ਸਿਰਫ਼ ਨਵੇਂ ਤਿਆਰ ਕੀਤੇ ਕੰਮ ਦਾ ਹੱਕ ਮਿਲੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਇਹ ਸਾਫ਼ ਕਰ ਸਕਦੇ ਹਾਂ ਕਿ ਨਵੇਂ ਕੰਮ ਦੀ ਮਾਲਕੀ ਤੁਹਾਡੀ ਹੋਵੇਗੀ, ਪਰ ਪੁਰਾਣੇ ਟੂਲ ਅਤੇ ਫਰੇਮਵਰਕ ਮੇਰੇ ਕੋਲ ਹੀ ਰਹਿਣਗੇ?",
            "counter": "ਠੇਕੇਦਾਰ ਆਪਣੇ ਪਹਿਲਾਂ ਤੋਂ ਮੌਜੂਦ ਟੂਲਜ਼ ਅਤੇ ਲਾਇਬ੍ਰੇਰੀਆਂ ਦਾ ਮਾਲਕ ਰਹੇਗਾ। ਕਲਾਇੰਟ ਨੂੰ ਪੂਰਾ ਭੁਗਤਾਨ ਹੋਣ 'ਤੇ ਹੀ ਨਵੇਂ ਕੰਮ ਦਾ ਹੱਕ ਮਿਲੇਗਾ।"
        }
    },
    "service_bond": {
        "en_simple": {
            "title": "Large fee if you leave early (Service Bond)",
            "why": "You must pay a heavy penalty or serve a forced lock-in period if you resign.",
            "ask": "Remove the bond completely, or limit reimbursement to actual, proven training expenses.",
            "fix": "Any training recovery shall be strictly pro-rated to actual documented expenses incurred by the employer.",
            "question": "Could we remove the service bond, or adjust it so any reimbursement is strictly pro-rata for actual, documented third-party training costs?",
            "counter": "Any recovery of specialized training costs shall be limited to actual, documented external training expenditures and reduced pro-rata for each completed month of service."
        },
        "hi": {
            "title": "सेवा बॉन्ड या भारी जुर्माना (Service Bond)",
            "why": "यदि आप तय समय से पहले नौकरी छोड़ते हैं, तो आपसे लाखों रुपयों का जुर्माना मांगा जा सकता है।",
            "ask": "बॉन्ड की शर्त हटवाएं या हर्जाने को केवल कंपनी द्वारा आपकी वास्तविक ट्रेनिंग पर हुए खर्च तक सीमित करें।",
            "fix": "ट्रेनिंग का खर्च केवल वास्तविक बिलों के आधार पर और काम किए गए महीनों के अनुसार आनुपातिक रूप से ही वसूला जाएगा।",
            "question": "क्या हम सर्विस बॉन्ड हटा सकते हैं, या इसे केवल वास्तविक प्रशिक्षण खर्चों की आनुपातिक भरपाई तक सीमित कर सकते हैं?",
            "counter": "प्रशिक्षण लागत की वसूली केवल वास्तविक बाहरी प्रशिक्षण व्यय तक सीमित होगी और सेवा के प्रत्येक पूरे महीने के लिए आनुपातिक रूप से कम होगी।"
        },
        "pa": {
            "title": "ਸੇਵਾ ਬਾਂਡ ਜਾਂ ਭਾਰੀ ਜੁਰਮਾਨਾ (Service Bond)",
            "why": "ਜੇ ਤੁਸੀਂ ਸਮੇਂ ਤੋਂ ਪਹਿਲਾਂ ਨੌਕਰੀ ਛੱਡਦੇ ਹੋ, ਤਾਂ ਤੁਹਾਡੇ 'ਤੇ ਲੱਖਾਂ ਰੁਪਏ ਦਾ ਜੁਰਮਾਨਾ ਲਗਾਇਆ ਜਾ ਸਕਦਾ ਹੈ।",
            "ask": "ਬਾਂਡ ਦੀ ਸ਼ਰਤ ਹਟਾਓ ਜਾਂ ਇਸਨੂੰ ਸਿਰਫ਼ ਤੁਹਾਡੀ ਸਿਖਲਾਈ 'ਤੇ ਹੋਏ ਅਸਲ ਖ਼ਰਚੇ ਤੱਕ ਸੀਮਤ ਕਰੋ।",
            "fix": "ਸਿਖਲਾਈ ਦਾ ਖ਼ਰਚਾ ਸਿਰਫ਼ ਅਸਲ ਬਿੱਲਾਂ ਅਨੁਸਾਰ ਅਤੇ ਕੰਮ ਕੀਤੇ ਸਮੇਂ ਦੇ ਹਿਸਾਬ ਨਾਲ ਹੀ ਲਿਆ ਜਾ ਸਕੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਸਰਵਿਸ ਬਾਂਡ ਹਟਾ ਸਕਦੇ ਹਾਂ, ਜਾਂ ਇਸਨੂੰ ਸਿਰਫ਼ ਅਸਲ ਸਿਖਲਾਈ ਖ਼ਰਚਿਆਂ ਦੀ ਭਰਪਾਈ ਤੱਕ ਹੀ ਸੀਮਤ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਸਿਖਲਾਈ ਖ਼ਰਚੇ ਦੀ ਵਸੂਲੀ ਸਿਰਫ਼ ਅਸਲ ਲਿਖਤੀ ਖ਼ਰਚਿਆਂ ਤੱਕ ਸੀਮਤ ਹੋਵੇਗੀ ਅਤੇ ਕੰਮ ਕੀਤੇ ਮਹੀਨਿਆਂ ਅਨੁਸਾਰ ਘਟਾਈ ਜਾਵੇਗੀ।"
        }
    },
    "doc_retention": {
        "en_simple": {
            "title": "Employer keeps your original certificates",
            "why": "The company holds your physical education degrees, preventing you from applying elsewhere.",
            "ask": "Demand that original documents are returned immediately after verification, keeping only copies.",
            "fix": "The employer shall verify original documents in the employee's presence and return them immediately.",
            "question": "Would it be acceptable if the company inspects and verifies original certificates on the joining date and retains only attested photocopies?",
            "counter": "The Company shall inspect original educational certificates for verification on the date of joining and return them the same day. Only photocopies shall be retained in HR files."
        },
        "hi": {
            "title": "मूल शैक्षणिक प्रमाणपत्र जमा रखना (Certificate Retention)",
            "why": "कंपनी आपके असली डिग्री और मार्कशीट अपने पास रख रही है, जो गैर-कानूनी है और आपको बंधक बनाता है।",
            "ask": "मूल दस्तावेज सत्यापन के तुरंत बाद वापस लेने और केवल फोटोकॉपी जमा करने की मांग करें।",
            "fix": "कंपनी कर्मचारी के मूल दस्तावेजों का सत्यापन करके उन्हें उसी दिन वापस लौटाएगी और केवल सत्यापित प्रतियां रखेगी।",
            "question": "क्या कंपनी जॉइनिंग के दिन मूल प्रमाणपत्रों का सत्यापन करके उन्हें तुरंत वापस कर केवल सत्यापित छायाप्रतियां रख सकती है?",
            "counter": "कंपनी जॉइनिंग की तारीख पर सत्यापन के लिए मूल प्रमाणपत्रों का निरीक्षण करेगी और उसी दिन लौटा देगी। केवल छायाप्रतियां रखी जाएंगी।"
        },
        "pa": {
            "title": "ਅਸਲ ਡਿਗਰੀਆਂ ਅਤੇ ਸਰਟੀਫਿਕੇਟ ਜ਼ਬਤ ਕਰਨਾ",
            "why": "ਕੰਪਨੀ ਤੁਹਾਡੇ ਅਸਲ ਸਰਟੀਫਿਕੇਟ ਆਪਣੇ ਕੋਲ ਰੱਖ ਰਹੀ ਹੈ, ਜੋ ਕਿ ਗੈਰ-ਕਾਨੂੰਨੀ ਹੈ ਅਤੇ ਤੁਹਾਡੀ ਆਜ਼ਾਦੀ ਖੋਹੰਦਾ ਹੈ।",
            "ask": "ਅਸਲ ਦਸਤਾਵੇਜ਼ ਚੈੱਕ ਕਰਨ ਤੋਂ ਤੁਰੰਤ ਬਾਅਦ ਵਾਪਸ ਮੰਗੋ ਅਤੇ ਸਿਰਫ਼ ਫੋਟੋਕਾਪੀਆਂ ਜਮ੍ਹਾ ਕਰਵਾਓ।",
            "fix": "ਕੰਪਨੀ ਅਸਲ ਸਰਟੀਫਿਕੇਟ ਉਸੇ ਦਿਨ ਚੈੱਕ ਕਰਕੇ ਵਾਪਸ ਕਰੇਗੀ ਅਤੇ ਸਿਰਫ਼ ਫ਼ੋਟੋਕਾਪੀਆਂ ਆਪਣੇ ਕੋਲ ਰੱਖੇਗੀ।",
            "question": "ਕੀ ਕੰਪਨੀ ਜੁਆਇਨਿੰਗ ਵਾਲੇ ਦਿਨ ਅਸਲ ਸਰਟੀਫਿਕੇਟਾਂ ਦੀ ਜਾਂਚ ਕਰਕੇ ਤੁਰੰਤ ਵਾਪਸ ਕਰ ਸਕਦੀ ਹੈ ਅਤੇ ਸਿਰਫ਼ ਫੋਟੋਕਾਪੀਆਂ ਰੱਖ ਸਕਦੀ ਹੈ?",
            "counter": "ਕੰਪਨੀ ਜੁਆਇਨ ਕਰਨ ਸਮੇਂ ਅਸਲ ਸਰਟੀਫਿਕੇਟਾਂ ਦੀ ਪੜਤਾਲ ਕਰਕੇ ਉਸੇ ਦਿਨ ਵਾਪਸ ਕਰ ਦੇਵੇਗੀ। ਐਚ.ਆਰ ਕੋਲ ਸਿਰਫ਼ ਫੋਟੋਕਾਪੀਆਂ ਰਹਿਣਗੀਆਂ।"
        }
    },
    "deposit_forfeit": {
        "en_simple": {
            "title": "Risk of losing your entire security deposit",
            "why": "The landlord or client can keep your deposit under vague pretexts without proof of damage.",
            "ask": "Require an itemized repair bill and a fixed 15-day refund deadline.",
            "fix": "The security deposit shall be refunded within fifteen (15) days of vacating, less documented damages.",
            "question": "Could we specify that the security deposit will be refunded in full within 15 days of vacating, less only verified unpaid utility bills or structural damage beyond normal wear and tear?",
            "counter": "The security deposit shall be refunded in full within fifteen (15) days of vacating the premises, subject only to deductions for documented unpaid utilities and physical damages beyond ordinary wear and tear."
        },
        "hi": {
            "title": "सुरक्षा जमा (Security Deposit) जब्त होने का खतरा",
            "why": "मकान मालिक बिना किसी ठोस नुकसान या सबूत के आपकी पूरी सुरक्षा राशि जब्त कर सकता है।",
            "ask": "रिफंड के लिए 15 दिन की निश्चित समय सीमा और कटौती के लिए वास्तविक बिल अनिवार्य करवाएं।",
            "fix": "परिसर खाली करने के 15 दिनों के भीतर सुरक्षा जमा वापस की जाएगी; कटौती केवल वास्तविक बिलों के साथ ही मान्य होगी।",
            "question": "क्या हम तय कर सकते हैं कि परिसर खाली करने के 15 दिनों के भीतर सुरक्षा जमा पूरी तरह वापस किया जाएगा?",
            "counter": "परिसर खाली करने के 15 दिनों के भीतर सुरक्षा जमा पूरी तरह वापस की जाएगी, केवल अप्रदत्त बिलों या प्रत्यक्ष नुकसान की कटौती की जा सकेगी।"
        },
        "pa": {
            "title": "ਸਕਿਓਰਿਟੀ ਡਿਪਾਜ਼ਿਟ ਜ਼ਬਤ ਹੋਣ ਦਾ ਖ਼ਤਰਾ",
            "why": "ਮਕਾਨ ਮਾਲਕ ਬਿਨਾਂ ਕਿਸੇ ਸਬੂਤ ਦੇ ਤੁਹਾਡੀ ਸਕਿਓਰਿਟੀ ਰਕਮ ਰੱਖ ਸਕਦਾ ਹੈ।",
            "ask": "ਰਕਮ ਵਾਪਸ ਕਰਨ ਲਈ 15 ਦਿਨਾਂ ਦਾ ਪੱਕਾ ਸਮਾਂ ਅਤੇ ਕਟੌਤੀ ਲਈ ਅਸਲ ਬਿੱਲ ਲਾਜ਼ਮੀ ਕਰੋ।",
            "fix": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਸਕਿਓਰਿਟੀ ਰਕਮ ਵਾਪਸ ਕੀਤੀ ਜਾਵੇਗੀ; ਕਟੌਤੀ ਸਿਰਫ਼ ਅਸਲ ਨੁਕਸਾਨ ਦੇ ਬਿੱਲ ਨਾਲ ਹੀ ਹੋਵੇਗੀ।",
            "question": "ਕੀ ਅਸੀਂ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ ਕਿ ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਸਕਿਓਰਿਟੀ ਡਿਪਾਜ਼ਿਟ ਪੂਰਾ ਵਾਪਸ ਕੀਤਾ ਜਾਵੇਗਾ?",
            "counter": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਸਕਿਓਰਿਟੀ ਰਕਮ ਪੂਰੀ ਵਾਪਸ ਕੀਤੀ ਜਾਵੇਗੀ, ਸਿਰਫ਼ ਬਕਾਇਆ ਬਿੱਲਾਂ ਦੀ ਕਟੌਤੀ ਹੀ ਹੋ ਸਕੇਗੀ।"
        }
    },
    "landlord_entry": {
        "en_simple": {
            "title": "Landlord can enter the premises anytime",
            "why": "Compromises your privacy by allowing the owner or brokers to walk in unannounced.",
            "ask": "Require at least 24 hours written notice before any non-emergency visit.",
            "fix": "The Landlord may enter for inspection only after providing at least 24 hours advance notice at mutually agreed times.",
            "question": "Could we include a clause requiring 24 hours' prior notice before property visits or inspections, except in case of emergencies?",
            "counter": "The Landlord may enter the premises for necessary inspection only after giving at least twenty-four (24) hours' advance notice, at mutually convenient times, except in genuine emergencies."
        },
        "hi": {
            "title": "मकान मालिक बिना पूर्व सूचना के कभी भी आ सकता है",
            "why": "मकान मालिक या दलाल बिना बताए आपके घर में आ सकते हैं, जिससे आपकी निजता (Privacy) खतरे में पड़ती है।",
            "ask": "आपातकाल के अलावा किसी भी निरीक्षण से पहले कम से कम 24 घंटे का लिखित नोटिस अनिवार्य करवाएं।",
            "fix": "मकान मालिक किसी भी निरीक्षण से कम से कम 24 घंटे पहले सूचना देगा और समय दोनों पक्षों की सुविधा अनुसार होगा।",
            "question": "क्या हम आपातकाल को छोड़कर मकान के निरीक्षण से कम से कम 24 घंटे पहले पूर्व सूचना अनिवार्य कर सकते हैं?",
            "counter": "मकान मालिक वास्तविक आपात स्थिति को छोड़कर कम से कम चौबीस (24) घंटे का पूर्व नोटिस देकर ही दोनों पक्षों की सुविधा अनुसार प्रवेश कर सकता है।"
        },
        "pa": {
            "title": "ਮਕਾਨ ਮਾਲਕ ਬਿਨਾਂ ਦੱਸੇ ਕਦੇ ਵੀ ਆ ਸਕਦਾ ਹੈ",
            "why": "ਮਾਲਕ ਬਿਨਾਂ ਪੁੱਛੇ ਮਕਾਨ ਅੰਦਰ ਦਾਖ਼ਲ ਹੋ ਸਕਦਾ ਹੈ, ਜਿਸ ਨਾਲ ਤੁਹਾਡੀ ਪਰਾਈਵੇਸੀ ਖ਼ਤਮ ਹੁੰਦੀ ਹੈ।",
            "ask": "ਕਿਸੇ ਵੀ ਫੇਰੀ ਤੋਂ ਪਹਿਲਾਂ ਘੱਟੋ-ਘੱਟ 24 ਘੰਟੇ ਪਹਿਲਾਂ ਲਿਖਤੀ ਸੂਚਨਾ ਦੇਣਾ ਲਾਜ਼ਮੀ ਕਰੋ।",
            "fix": "ਮਕਾਨ ਮਾਲਕ ਆਉਣ ਤੋਂ 24 ਘੰਟੇ ਪਹਿਲਾਂ ਸੂਚਿਤ ਕਰੇਗਾ ਅਤੇ ਸਮਾਂ ਦੋਵਾਂ ਦੀ ਸਹੂਲਤ ਅਨੁਸਾਰ ਹੋਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਐਮਰਜੈਂਸੀ ਤੋਂ ਬਿਨਾਂ ਮਕਾਨ ਦੀ ਜਾਂਚ ਲਈ 24 ਘੰਟੇ ਪਹਿਲਾਂ ਸੂਚਨਾ ਦੇਣਾ ਲਾਜ਼ਮੀ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਮਕਾਨ ਮਾਲਕ ਅਸਲ ਐਮਰਜੈਂਸੀ ਤੋਂ ਬਿਨਾਂ ਘੱਟੋ-ਘੱਟ 24 ਘੰਟੇ ਪਹਿਲਾਂ ਲਿਖਤੀ ਸੂਚਨਾ ਦੇ ਕੇ ਹੀ ਆਪਸੀ ਸਹੂਲਤ ਅਨੁਸਾਰ ਅੰਦਰ ਆ ਸਕਦਾ ਹੈ।"
        }
    },
    "rent_hike": {
        "en_simple": {
            "title": "Unpredictable or very steep rent increase",
            "why": "The rent can be hiked abruptly beyond normal inflation rates upon renewal.",
            "ask": "Cap the maximum annual rent increase between 5% and 8%.",
            "fix": "Any rent increase upon renewal shall not exceed five percent (5%) of the monthly rent.",
            "question": "Could we cap the annual rent escalation at 5% to 7% upon renewal, rather than leaving it open-ended?",
            "counter": "In the event the agreement is renewed for an additional term, the monthly rent shall increase by no more than five percent (5%) of the then-current rent."
        },
        "hi": {
            "title": "किराए में बहुत भारी या अप्रत्याशित वृद्धि",
            "why": "नवीनीकरण पर मकान मालिक बिना किसी सीमा के मनमाना किराया बढ़ा सकता है।",
            "ask": "वार्षिक किराया वृद्धि की अधिकतम सीमा 5% से 8% के बीच तय करवाएं।",
            "fix": "नवीनीकरण पर किराए में वृद्धि वर्तमान किराए के अधिकतम 5% से अधिक नहीं होगी।",
            "question": "क्या हम नवीनीकरण पर वार्षिक किराया वृद्धि को अनिश्चित रखने के बजाय 5% से 7% तक सीमित कर सकते हैं?",
            "counter": "अनुबंध के नवीनीकरण की स्थिति में मासिक किराए में वर्तमान किराए के अधिकतम पांच प्रतिशत (5%) से अधिक की वृद्धि नहीं होगी।"
        },
        "pa": {
            "title": "ਕਿਰਾਏ ਵਿੱਚ ਬਹੁਤ ਜ਼ਿਆਦਾ ਜਾਂ ਮਨਮਰਜ਼ੀ ਦਾ ਵਾਧਾ",
            "why": "ਮਿਆਦ ਪੂਰੀ ਹੋਣ 'ਤੇ ਮਾਲਕ ਆਪਣੀ ਮਰਜ਼ੀ ਨਾਲ ਬੇਹਿਸਾਬ ਕਿਰਾਇਆ ਵਧਾ ਸਕਦਾ ਹੈ।",
            "ask": "ਕਿਰਾਏ ਦੇ ਸਾਲਾਨਾ ਵਾਧੇ ਦੀ ਹੱਦ 5% ਤੋਂ 8% ਵਿਚਕਾਰ ਤੈਅ ਕਰੋ।",
            "fix": "ਨਵੀਨੀਕਰਨ 'ਤੇ ਕਿਰਾਏ ਵਿੱਚ ਵਾਧਾ ਪਿਛਲੇ ਕਿਰਾਏ ਦੇ ਵੱਧ ਤੋਂ ਵੱਧ 5% ਤੋਂ ਵੱਧ ਨਹੀਂ ਹੋਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਸਾਲਾਨਾ ਕਿਰਾਏ ਦੇ ਵਾਧੇ ਨੂੰ ਖੁੱਲ੍ਹਾ ਛੱਡਣ ਦੀ ਬਜਾਏ 5% ਤੋਂ 7% ਤੱਕ ਸੀਮਤ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਸਮਝੌਤਾ ਵਧਣ ਦੀ ਸੂਰਤ ਵਿੱਚ ਮਹੀਨਾਵਾਰ ਕਿਰਾਏ ਵਿੱਚ ਵੱਧ ਤੋਂ ਵੱਧ 5% ਦਾ ਵਾਧਾ ਹੀ ਕੀਤਾ ਜਾਵੇਗਾ।"
        }
    },
    "unlimited_revisions": {
        "en_simple": {
            "title": "Unlimited revisions trap",
            "why": "You could be forced to rework deliverables endlessly without additional compensation.",
            "ask": "Limit included revisions to 2 rounds; additional revisions billed at an hourly rate.",
            "fix": "The project fee includes up to two (2) rounds of revisions. Further changes shall be billed separately.",
            "question": "Could we define the project scope to include up to two rounds of revisions, with additional scope changes billed at an agreed hourly rate?",
            "counter": "The agreed fee includes two (2) consolidated rounds of feedback and revisions. Any additional changes or scope expansions shall be billed at ₹[rate]/hour."
        },
        "hi": {
            "title": "असीमित संशोधनों का जाल (Unlimited Revisions)",
            "why": "क्लाइंट आपसे बिना किसी अतिरिक्त भुगतान के बार-बार बदलाव करवा सकता है, जिससे आपका प्रोजेक्ट कभी खत्म नहीं होगा।",
            "ask": "संशोधन के अधिकतम 2 दौर तय करें; आगे के बदलावों के लिए प्रति घंटा शुल्क मांगें।",
            "fix": "परियोजना शुल्क में अधिकतम दो (2) दौर के संशोधन शामिल हैं। अतिरिक्त संशोधनों का अलग से भुगतान किया जाएगा।",
            "question": "क्या हम संशोधन के अधिकतम 2 दौर तय कर सकते हैं, और अतिरिक्त बदलावों के लिए सहमत प्रति घंटा दर तय कर सकते हैं?",
            "counter": "सहमत शुल्क में प्रतिक्रिया और संशोधन के दो (2) दौर शामिल हैं। किसी भी अतिरिक्त संशोधन का अलग से प्रति घंटा बिल दिया जाएगा।"
        },
        "pa": {
            "title": "ਬੇਹਿਸਾਬ ਬਦਲਾਅ ਅਤੇ ਸੋਧਾਂ ਦਾ ਜਾਲ (Unlimited Revisions)",
            "why": "ਕਲਾਇੰਟ ਬਿਨਾਂ ਵਾਧੂ ਪੈਸੇ ਦਿੱਤੇ ਤੁਹਾਡੇ ਤੋਂ ਵਾਰ-ਵਾਰ ਕੰਮ ਬਦਲਵਾ ਸਕਦਾ ਹੈ, ਜਿਸ ਨਾਲ ਪ੍ਰੋਜੈਕਟ ਕਦੇ ਖ਼ਤਮ ਨਹੀਂ ਹੋਵੇਗਾ।",
            "ask": "ਸੋਧਾਂ ਦੇ ਵੱਧ ਤੋਂ ਵੱਧ 2 ਗੇੜ ਤੈਅ ਕਰੋ; ਹੋਰ ਬਦਲਾਅ ਲਈ ਪ੍ਰਤੀ ਘੰਟਾ ਫੀਸ ਰੱਖੋ।",
            "fix": "ਫੀਸ ਵਿੱਚ ਸਿਰਫ਼ ਦੋ (2) ਵਾਰ ਸੁਧਾਰ ਸ਼ਾਮਲ ਹਨ। ਇਸ ਤੋਂ ਵੱਧ ਕੰਮ ਲਈ ਵੱਖਰਾ ਭੁਗਤਾਨ ਹੋਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਕੰਮ ਵਿੱਚ ਸੋਧਾਂ ਦੇ ਵੱਧ ਤੋਂ ਵੱਧ 2 ਗੇੜ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ ਅਤੇ ਵਾਧੂ ਕੰਮ ਲਈ ਪ੍ਰਤੀ ਘੰਟਾ ਰੇਟ ਰੱਖ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਸਹਿਮਤ ਫੀਸ ਵਿੱਚ ਸੁਧਾਰ ਦੇ ਦੋ (2) ਗੇੜ ਸ਼ਾਮਲ ਹਨ। ਕਿਸੇ ਵੀ ਹੋਰ ਵਾਧੂ ਬਦਲਾਅ ਲਈ ਪ੍ਰਤੀ ਘੰਟਾ ਵੱਖਰਾ ਭੁਗਤਾਨ ਕੀਤਾ ਜਾਵੇਗਾ।"
        }
    },
    "long_notice": {
        "en_simple": {
            "title": "Notice period is too long",
            "why": "A notice period longer than 60-90 days delays your next job transition.",
            "ask": "Ask for a mutual 30 days notice period.",
            "fix": "Either party may terminate employment by giving thirty (30) days prior written notice.",
            "question": "Could we align the notice period to a standard 30 days for both parties?",
            "counter": "Either party may terminate employment by giving thirty (30) days' prior written notice to the other party."
        },
        "hi": {
            "title": "नोटिस अवधि अत्यधिक लंबी है (Long Notice Period)",
            "why": "60 से 90 दिनों का लंबा नोटिस पीरियड आपके अगले करियर अवसर और नई नौकरी में बड़ी बाधा बनता है।",
            "ask": "नोटिस अवधि को दोनों पक्षों के लिए समान 30 दिन करवाने की मांग करें।",
            "fix": "कोई भी पक्ष तीस (30) दिनों का पूर्व लिखित नोटिस देकर सेवा समाप्त कर सकता है।",
            "question": "क्या हम नोटिस अवधि को दोनों पक्षों के लिए सामान्य 30 दिन तय कर सकते हैं?",
            "counter": "कोई भी पक्ष दूसरे पक्ष को तीस (30) दिनों का पूर्व लिखित नोटिस देकर इस सेवा को समाप्त कर सकता है।"
        },
        "pa": {
            "title": "ਨੋਟਿਸ ਦੀ ਮਿਆਦ ਬਹੁਤ ਲੰਬੀ ਹੈ (Long Notice Period)",
            "why": "2 ਤੋਂ 3 ਮਹੀਨਿਆਂ ਦਾ ਲੰਮਾ ਨੋਟਿਸ ਪੀਰੀਅਡ ਤੁਹਾਡੀ ਨਵੀਂ ਨੌਕਰੀ ਸ਼ੁਰੂ ਕਰਨ ਵਿੱਚ ਵੱਡੀ ਰੁਕਾਵਟ ਬਣਦਾ ਹੈ।",
            "ask": "ਨੋਟਿਸ ਪੀਰੀਅਡ ਨੂੰ ਦੋਵਾਂ ਧਿਰਾਂ ਲਈ 30 ਦਿਨ ਕਰਨ ਦੀ ਮੰਗ ਕਰੋ।",
            "fix": "ਕੋਈ ਵੀ ਧਿਰ 30 ਦਿਨਾਂ ਦਾ ਲਿਖਤੀ ਨੋਟਿਸ ਦੇ ਕੇ ਨੌਕਰੀ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ।",
            "question": "ਕੀ ਅਸੀਂ ਨੋਟਿਸ ਦੀ ਮਿਆਦ ਦੋਵਾਂ ਧਿਰਾਂ ਲਈ ਆਮ 30 ਦਿਨਾਂ ਦੀ ਰੱਖ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਕੋਈ ਵੀ ਧਿਰ ਦੂਜੀ ਧਿਰ ਨੂੰ ਤੀਹ (30) ਦਿਨਾਂ ਦਾ ਅਗਾਊਂ ਲਿਖਤੀ ਨੋਟਿਸ ਦੇ ਕੇ ਸੇਵਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ।"
        }
    },
    "terminate_no_pay": {
        "en_simple": {
            "title": "Client can end it and skip payment",
            "why": "You could do most of the work and then be told to stop, with nothing paid for it, or be forced to forfeit unpaid fees.",
            "ask": "Ask for payment for all work completed up to the termination date.",
            "fix": "On termination for any reason, the Client shall pay pro-rata for all work completed up to the date of termination.",
            "question": "Could we ensure that in the event of termination, the client pays pro-rata for all work completed and milestones achieved up to the termination date?",
            "counter": "Upon termination of this agreement for any reason, the Client shall promptly pay the Freelancer for all hours worked and deliverables completed up to the date of termination."
        },
        "hi": {
            "title": "क्लाइंट कभी भी काम रुकवाकर भुगतान रोक सकता है",
            "why": "क्लाइंट बिना किसी कारण के कभी भी अनुबंध समाप्त कर सकता है और किए गए काम का भुगतान करने से इनकार कर सकता है।",
            "ask": "समाप्ति की तारीख तक किए गए सभी काम और माइलस्टोन का पूरा आनुपातिक भुगतान सुनिश्चित करवाएं।",
            "fix": "अनुबंध समाप्त होने पर, क्लाइंट समाप्ति की तारीख तक किए गए सभी काम का पूरा आनुपातिक भुगतान करेगा।",
            "question": "यदि काम बीच में समाप्त किया जाता है, तो क्या हम यह तय कर सकते हैं कि समाप्ति की तारीख तक किए गए सभी काम का आनुपातिक भुगतान किया जाएगा?",
            "counter": "अनुबंध समाप्त होने की दशा में, क्लाइंट द्वारा समाप्ति तिथि तक पूरे किए गए सभी कार्यों और माइलस्टोन का पूर्ण भुगतान तुरंत किया जाएगा।"
        },
        "pa": {
            "title": "ਕਲਾਇੰਟ ਕੰਮ ਰੁਕਵਾ ਕੇ ਪੈਸੇ ਰੋਕ ਸਕਦਾ ਹੈ",
            "why": "ਕਲਾਇੰਟ ਕੰਮ ਪੂਰਾ ਹੋਣ ਦੇ ਨੇੜੇ ਪਹੁੰਚ ਕੇ ਵੀ ਸਮਝੌਤਾ ਰੱਦ ਕਰ ਸਕਦਾ ਹੈ ਅਤੇ ਤੁਹਾਨੂੰ ਤੁਹਾਡੀ ਮਿਹਨਤ ਦੇ ਪੈਸੇ ਨਹੀਂ ਮਿਲਣਗੇ।",
            "ask": "ਕੰਮ ਰੁਕਣ ਦੀ ਮਿਤੀ ਤੱਕ ਕੀਤੇ ਸਾਰੇ ਕੰਮ ਦਾ ਪੂਰਾ ਬਣਦਾ ਭੁਗਤਾਨ ਯਕੀਨੀ ਬਣਾਓ।",
            "fix": "ਸਮਝੌਤਾ ਖ਼ਤਮ ਹੋਣ 'ਤੇ ਕਲਾਇੰਟ ਉਸ ਦਿਨ ਤੱਕ ਹੋਏ ਸਾਰੇ ਕੰਮ ਦਾ ਪੂਰਾ ਹਿਸਾਬ ਕਰਕੇ ਭੁਗਤਾਨ ਕਰੇਗਾ।",
            "question": "ਜੇਕਰ ਕੰਮ ਰੱਦ ਹੁੰਦਾ ਹੈ, ਤਾਂ ਕੀ ਅਸੀਂ ਇਹ ਯਕੀਨੀ ਬਣਾ ਸਕਦੇ ਹਾਂ ਕਿ ਹੁਣ ਤੱਕ ਹੋਏ ਸਾਰੇ ਕੰਮ ਦਾ ਪੂਰਾ ਭੁਗਤਾਨ ਮਿਲੇਗਾ?",
            "counter": "ਸਮਝੌਤਾ ਕਿਸੇ ਵੀ ਕਾਰਨ ਰੱਦ ਹੋਣ 'ਤੇ, ਕਲਾਇੰਟ ਠੇਕੇਦਾਰ ਨੂੰ ਰੱਦ ਹੋਣ ਦੀ ਮਿਤੀ ਤੱਕ ਕੀਤੇ ਸਾਰੇ ਕੰਮ ਅਤੇ ਮਾਈਲਸਟੋਨ ਦੀ ਪੂਰੀ ਰਕਮ ਤੁਰੰਤ ਅਦਾ ਕਰੇਗਾ।"
        }
    },
    "pay_on_approval": {
        "en_simple": {
            "title": "Payment depends on client's subjective approval",
            "why": "The client can withhold fees indefinitely simply by saying they are dissatisfied with the aesthetics or look and feel.",
            "ask": "Add an objective acceptance criteria and a 7-day deemed acceptance clause.",
            "fix": "Deliverables shall be deemed accepted if the Client does not provide written, objective objections within seven (7) days of delivery.",
            "question": "Could we add a deemed acceptance clause stating that deliverables are accepted if no written revisions are requested within 7 business days of delivery?",
            "counter": "Deliverables shall be deemed approved and accepted if the Client does not provide written, specific feedback within seven (7) business days of submission."
        },
        "hi": {
            "title": "भुगतान क्लाइंट की व्यक्तिगत पसंद पर निर्भर है",
            "why": "क्लाइंट बिना किसी तकनीकी दोष के केवल यह कहकर पैसे रोक सकता है कि उसे डिज़ाइन या रंग पसंद नहीं आया।",
            "ask": "भुगतान को लिखित तकनीकी मानकों से जोड़ें और 7 दिनों की स्वचालित स्वीकृति (Deemed Acceptance) धारा जोड़ें।",
            "fix": "यदि क्लाइंट डिलीवरी के सात (7) दिनों के भीतर कोई ठोस लिखित आपत्ति नहीं देता है, तो कार्य स्वतः स्वीकृत माना जाएगा।",
            "question": "क्या हम स्वीकृति को तकनीकी विनिर्देशों से जोड़ सकते हैं, जिसमें 7 कार्य दिवसों में लिखित आपत्ति न आने पर कार्य स्वीकृत माना जाए?",
            "counter": "यदि ग्राहक सुपुर्दगी के सात (7) व्यावसायिक दिनों के भीतर विशिष्ट लिखित प्रतिक्रिया प्रदान नहीं करता है, तो कार्य स्वीकृत और भुगतान योग्य माना जाएगा।"
        },
        "pa": {
            "title": "ਭੁਗਤਾਨ ਕਲਾਇੰਟ ਦੀ ਮਰਜ਼ੀ ਜਾਂ ਪਸੰਦ 'ਤੇ ਨਿਰਭਰ ਹੈ",
            "why": "ਕਲਾਇੰਟ ਬਿਨਾਂ ਕਿਸੇ ਤਕਨੀਕੀ ਖ਼ਾਮੀ ਦੇ ਸਿਰਫ਼ ਆਪਣੀ ਨਿੱਜੀ ਪਸੰਦ ਦਾ ਬਹਾਨਾ ਬਣਾ ਕੇ ਤੁਹਾਡੀ ਫੀਸ ਰੋਕ ਸਕਦਾ ਹੈ।",
            "ask": "ਕੰਮ ਦੀ ਮਨਜ਼ੂਰੀ ਲਈ 7 ਦਿਨਾਂ ਦਾ ਸਮਾਂ ਤੈਅ ਕਰੋ, ਜਿਸ ਤੋਂ ਬਾਅਦ ਕੰਮ ਆਪਣੇ ਆਪ ਮਨਜ਼ੂਰ ਮੰਨਿਆ ਜਾਵੇ।",
            "fix": "ਜੇਕਰ ਕਲਾਇੰਟ ਕੰਮ ਮਿਲਣ ਦੇ ਸੱਤ (7) ਦਿਨਾਂ ਅੰਦਰ ਕੋਈ ਲਿਖਤੀ ਇਤਰਾਜ਼ ਨਹੀਂ ਕਰਦਾ, ਤਾਂ ਕੰਮ ਮਨਜ਼ੂਰ ਮੰਨਿਆ ਜਾਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਕੰਮ ਮਿਲਣ ਤੋਂ ਬਾਅਦ 7 ਦਿਨਾਂ ਅੰਦਰ ਲਿਖਤੀ ਫੀਡਬੈਕ ਨਾ ਆਉਣ 'ਤੇ ਕੰਮ ਨੂੰ ਮਨਜ਼ੂਰ ਮੰਨਣ ਦੀ ਸ਼ਰਤ ਜੋੜ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਜੇਕਰ ਕਲਾਇੰਟ ਕੰਮ ਸੌਂਪਣ ਦੇ 7 ਕੰਮਕਾਜੀ ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਕੋਈ ਲਿਖਤੀ ਖ਼ਾਮੀ ਨਹੀਂ ਦੱਸਦਾ, ਤਾਂ ਕੰਮ ਮਨਜ਼ੂਰ ਮੰਨਿਆ ਜਾਵੇਗਾ ਅਤੇ ਫੀਸ ਦੇਣੀ ਪਵੇਗੀ।"
        }
    },
    "exclusivity": {
        "en_simple": {
            "title": "Exclusivity restricts taking other clients",
            "why": "You are barred from providing services to any other clients during the term of the agreement.",
            "ask": "Remove full exclusivity or require a guaranteed full-time retainer fee.",
            "fix": "Freelancer remains free to render services to non-competing third parties provided confidentiality is maintained.",
            "question": "Could we remove exclusivity so I am free to take other non-conflicting clients?",
            "counter": "The Contractor is free to perform services for other parties during this engagement, provided confidentiality is maintained."
        },
        "hi": {
            "title": "अन्य ग्राहकों के लिए काम करने पर पूर्ण रोक (Exclusivity)",
            "why": "यह धारा आपको अनुबंध की अवधि के दौरान किसी भी अन्य ग्राहक के लिए काम करने से पूरी तरह रोकती है।",
            "ask": "पूर्ण रोक हटाएं या इसके बदले में पूर्णकालिक रिटेनर शुल्क की गारंटी मांगें।",
            "fix": "गोपनीयता बनाए रखने की शर्त पर ठेकेदार अन्य गैर-प्रतिस्पर्धी ग्राहकों को सेवाएं प्रदान करने के लिए स्वतंत्र रहेगा।",
            "question": "क्या हम विशिष्टता (Exclusivity) हटा सकते हैं ताकि मैं गोपनीयता बनाए रखते हुए अन्य ग्राहकों के लिए भी काम कर सकूं?",
            "counter": "ठेकेदार गोपनीयता बनाए रखते हुए अन्य तीसरे पक्षों को सेवाएं प्रदान करने के लिए पूरी तरह स्वतंत्र रहेगा।"
        },
        "pa": {
            "title": "ਦੂਜੇ ਕਲਾਇੰਟਾਂ ਦਾ ਕੰਮ ਕਰਨ 'ਤੇ ਪੂਰੀ ਪਾਬੰਦੀ (Exclusivity)",
            "why": "ਇਹ ਸ਼ਰਤ ਤੁਹਾਨੂੰ ਸਮਝੌਤੇ ਦੌਰਾਨ ਕਿਸੇ ਵੀ ਹੋਰ ਕਲਾਇੰਟ ਦਾ ਕੰਮ ਕਰਨ ਤੋਂ ਰੋਕਦੀ ਹੈ, ਜਿਸ ਨਾਲ ਤੁਹਾਡੀ ਕਮਾਈ ਪ੍ਰਭਾਵਿਤ ਹੋ ਸਕਦੀ ਹੈ।",
            "ask": "ਪਾਬੰਦੀ ਹਟਾਓ ਜਾਂ ਇਸਦੇ ਬਦਲੇ ਪੂਰੀ ਤਨਖ਼ਾਹ ਵਾਲੇ ਰਿਟੇਨਰ ਦੀ ਮੰਗ ਕਰੋ।",
            "fix": "ਗੁਪਤਤਾ ਬਣਾਈ ਰੱਖਣ ਦੀ ਸ਼ਰਤ 'ਤੇ ਠੇਕੇਦਾਰ ਹੋਰ ਗਾਹਕਾਂ ਦਾ ਕੰਮ ਕਰਨ ਲਈ ਪੂਰੀ ਤਰ੍ਹਾਂ ਆਜ਼ਾਦ ਰਹੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਇਹ ਪਾਬੰਦੀ ਹਟਾ ਸਕਦੇ ਹਾਂ ਤਾਂ ਜੋ ਮੈਂ ਗੁਪਤਤਾ ਕਾਇਮ ਰੱਖਦਿਆਂ ਹੋਰਨਾਂ ਲਈ ਵੀ ਕੰਮ ਕਰ ਸਕਾਂ?",
            "counter": "ਠੇਕੇਦਾਰ ਗੁਪਤਤਾ ਦੀ ਪਾਲਣਾ ਕਰਦੇ ਹੋਏ ਹੋਰ ਗਾਹਕਾਂ ਨੂੰ ਆਪਣੀਆਂ ਸੇਵਾਵਾਂ ਦੇਣ ਲਈ ਪੂਰੀ ਤਰ੍ਹਾਂ ਆਜ਼ਾਦ ਰਹੇਗਾ।"
        }
    },
    "freelancer_penalty": {
        "en_simple": {
            "title": "Heavy unilateral penalty on delays",
            "why": "Imposes steep penalties solely on you without reciprocal obligations or cure periods.",
            "ask": "Cap penalties to reasonable liquidated damages and provide a 7-day cure period.",
            "fix": "Penalties for delay shall not exceed 5% of the affected milestone fee and require written cure notice.",
            "question": "Could we include a 7-day written cure period before any delay penalties are assessed?",
            "counter": "In the event of delay, Contractor shall have seven (7) days following written notice to cure before liquidated damages apply."
        },
        "hi": {
            "title": "एकतरफा भारी जुर्माना और पेनल्टी",
            "why": "देरी होने पर केवल आप पर भारी जुर्माना लगाया गया है, जबकि क्लाइंट पर कोई जिम्मेदारी नहीं है।",
            "ask": "जुर्माने को उचित सीमा तक सीमित करें और सुधार के लिए कम से कम 7 दिन का समय अनिवार्य करें।",
            "fix": "देरी के लिए जुर्माना संबंधित माइलस्टोन के 5% से अधिक नहीं होगा और 7 दिन का सुधारात्मक नोटिस आवश्यक होगा।",
            "question": "क्या हम किसी भी जुर्माने से पहले 7 दिनों की लिखित सुधारात्मक अवधि (cure period) शामिल कर सकते हैं?",
            "counter": "देरी की स्थिति में, ठेकेदार को लिखित सूचना के बाद सुधार के लिए 7 कार्य दिवसों का समय दिया जाएगा।"
        },
        "pa": {
            "title": "ਇਕਪਾਸੜ ਭਾਰੀ ਜੁਰਮਾਨਾ ਅਤੇ ਪੈਨਲਟੀ",
            "why": "ਕੰਮ ਵਿੱਚ ਦੇਰੀ ਹੋਣ 'ਤੇ ਸਿਰਫ਼ ਤੁਹਾਡੇ 'ਤੇ ਵੱਡਾ ਜੁਰਮਾਨਾ ਲਗਾਇਆ ਗਿਆ ਹੈ, ਜਦਕਿ ਕਲਾਇੰਟ ਦੀ ਕੋਈ ਜ਼ਿੰਮੇਵਾਰੀ ਨਹੀਂ।",
            "ask": "ਜੁਰਮਾਨੇ ਦੀ ਵੱਧ ਤੋਂ ਵੱਧ ਹੱਦ ਤੈਅ ਕਰੋ ਅਤੇ ਕੰਮ ਠੀਕ ਕਰਨ ਲਈ ਘੱਟੋ-ਘੱਟ 7 ਦਿਨਾਂ ਦਾ ਸਮਾਂ ਮੰਗੋ।",
            "fix": "ਦੇਰੀ ਦਾ ਜੁਰਮਾਨਾ ਫੀਸ ਦੇ 5% ਤੋਂ ਵੱਧ ਨਹੀਂ ਹੋਵੇਗਾ ਅਤੇ 7 ਦਿਨਾਂ ਦਾ ਲਿਖਤੀ ਨੋਟਿਸ ਲਾਜ਼ਮੀ ਹੋਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਕੋਈ ਵੀ ਜੁਰਮਾਨਾ ਲਗਾਉਣ ਤੋਂ ਪਹਿਲਾਂ 7 ਦਿਨਾਂ ਦਾ ਲਿਖਤੀ ਸੁਧਾਰ ਸਮਾਂ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਦੇਰੀ ਹੋਣ 'ਤੇ, ਠੇਕੇਦਾਰ ਨੂੰ ਕੰਮ ਠੀਕ ਕਰਨ ਲਈ ਲਿਖਤੀ ਸੂਚਨਾ ਤੋਂ ਬਾਅਦ 7 ਦਿਨਾਂ ਦਾ ਸਮਾਂ ਮਿਲੇਗਾ।"
        }
    },
    "salary_deduction": {
        "en_simple": {
            "title": "Unilateral salary deductions",
            "why": "Allows the employer to deduct money from your paycheck arbitrarily.",
            "ask": "Limit deductions strictly to statutory taxes and agreed written employee authorizations.",
            "fix": "No deductions shall be made from salary except statutory deductions required by applicable law.",
            "question": "Can we confirm that salary deductions will be limited strictly to statutory obligations mandated by law?",
            "counter": "Employer shall make no deductions from Employee's compensation other than those required by law."
        },
        "hi": {
            "title": "वेतन में से मनमानी कटौती का अधिकार",
            "why": "कंपनी बिना स्पष्ट कारण या जांच के आपके वेतन में से पैसे काटने का अधिकार सुरक्षित रखती है।",
            "ask": "कटौती को केवल कानूनी करों और लिखित सहमति तक ही सीमित करवाएं।",
            "fix": "लागू कानून द्वारा अनिवार्य वैधानिक कटौतियों के अलावा वेतन से कोई कटौती नहीं की जाएगी।",
            "question": "क्या हम यह पुष्टि कर सकते हैं कि वेतन कटौती केवल कानूनी रूप से अनिवार्य करों तक सीमित होगी?",
            "counter": "कानून द्वारा आवश्यक कटौतियों के अलावा नियोक्ता कर्मचारी के वेतन से कोई अन्य कटौती नहीं करेगा।"
        },
        "pa": {
            "title": "ਤਨਖ਼ਾਹ ਵਿੱਚੋਂ ਮਨਮਰਜ਼ੀ ਦੀ ਕਟੌਤੀ",
            "why": "ਕੰਪਨੀ ਬਿਨਾਂ ਕਿਸੇ ਸਪਸ਼ਟ ਕਾਰਨ ਜਾਂ ਜਾਂਚ ਦੇ ਤੁਹਾਡੀ ਤਨਖ਼ਾਹ ਵਿੱਚੋਂ ਪੈਸੇ ਕੱਟ ਸਕਦੀ ਹੈ।",
            "ask": "ਕਟੌਤੀ ਨੂੰ ਸਿਰਫ਼ ਸਰਕਾਰੀ ਟੈਕਸਾਂ ਅਤੇ ਤੁਹਾਡੀ ਲਿਖਤੀ ਮਨਜ਼ੂਰੀ ਤੱਕ ਹੀ ਸੀਮਤ ਰੱਖੋ।",
            "fix": "ਕਾਨੂੰਨੀ ਤੌਰ 'ਤੇ ਲਾਜ਼ਮੀ ਕਟੌਤੀਆਂ ਤੋਂ ਇਲਾਵਾ ਤਨਖ਼ਾਹ ਵਿੱਚੋਂ ਕੋਈ ਹੋਰ ਕਟੌਤੀ ਨਹੀਂ ਕੀਤੀ ਜਾਵੇਗੀ।",
            "question": "ਕੀ ਅਸੀਂ ਇਹ ਪੱਕਾ ਕਰ ਸਕਦੇ ਹਾਂ ਕਿ ਤਨਖ਼ਾਹ ਵਿੱਚੋਂ ਸਿਰਫ਼ ਕਾਨੂੰਨੀ ਕਟੌਤੀਆਂ ਹੀ ਕੀਤੀਆਂ ਜਾਣਗੀਆਂ?",
            "counter": "ਕਾਨੂੰਨ ਅਨੁਸਾਰ ਲਾਜ਼ਮੀ ਕਟੌਤੀਆਂ ਤੋਂ ਇਲਾਵਾ ਕੰਪਨੀ ਮੁਲਾਜ਼ਮ ਦੀ ਤਨਖ਼ਾਹ ਵਿੱਚੋਂ ਕੋਈ ਕਟੌਤੀ ਨਹੀਂ ਕਰੇਗੀ।"
        }
    },
    "unpaid_overtime": {
        "en_simple": {
            "title": "Mandatory uncompensated overtime",
            "why": "Requires unlimited extra hours of work without overtime pay or compensatory time off.",
            "ask": "Define standard working hours (40 hrs/week) and provide compensatory off or overtime pay.",
            "fix": "Standard hours are 40 hours per week; any authorized overtime shall be compensated at statutory rates.",
            "question": "Could we define standard working hours and specify overtime compensation or compensatory time off?",
            "counter": "Standard working hours shall be 40 hours per week, with authorized overtime eligible for compensatory time off."
        },
        "hi": {
            "title": "बिना अतिरिक्त वेतन के ओवरटाइम",
            "why": "अनुबंध आपको बिना किसी अतिरिक्त भत्ते या भुगतान के लंबे समय तक काम करने के लिए बाध्य करता है।",
            "ask": "काम के मानक घंटे (40 घंटे/सप्ताह) तय करें और ओवरटाइम के लिए अतिरिक्त भुगतान या छुट्टी मांगें।",
            "fix": "काम के सामान्य घंटे 40 घंटे प्रति सप्ताह होंगे; अतिरिक्त काम के लिए कानूनन ओवरटाइम दिया जाएगा।",
            "question": "क्या हम काम के सामान्य घंटे तय कर सकते हैं और अतिरिक्त काम के लिए मुआवजे का प्रावधान रख सकते हैं?",
            "counter": "सामान्य कार्य समय 40 घंटे प्रति सप्ताह होगा, और अतिरिक्त काम के बदले क्षतिपूर्ति अवकाश दिया जाएगा।"
        },
        "pa": {
            "title": "ਬਿਨਾਂ ਵਾਧੂ ਪੈਸਿਆਂ ਦੇ ਓਵਰਟਾਈਮ",
            "why": "ਸਮਝੌਤਾ ਤੁਹਾਨੂੰ ਬਿਨਾਂ ਕਿਸੇ ਵਾਧੂ ਭੱਤੇ ਦੇ ਲੰਮੇ ਸਮੇਂ ਲਈ ਕੰਮ ਕਰਨ ਲਈ ਮਜਬੂਰ ਕਰਦਾ ਹੈ।",
            "ask": "ਕੰਮ ਦੇ ਪੱਕੇ ਘੰਟੇ (40 ਘੰਟੇ/ਹਫ਼ਤਾ) ਤੈਅ ਕਰੋ ਅਤੇ ਵਾਧੂ ਕੰਮ ਲਈ ਵਾਧੂ ਪੈਸੇ ਜਾਂ ਛੁੱਟੀ ਮੰਗੋ।",
            "fix": "ਆਮ ਕੰਮ ਦੇ ਘੰਟੇ 40 ਘੰਟੇ ਪ੍ਰਤੀ ਹਫ਼ਤਾ ਹੋਣਗੇ; ਵਾਧੂ ਕੰਮ ਲਈ ਬਣਦਾ ਭੁਗਤਾਨ ਕੀਤਾ ਜਾਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਕੰਮ ਦੇ ਪੱਕੇ ਘੰਟੇ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ ਅਤੇ ਵਾਧੂ ਕੰਮ ਲਈ ਮੁਆਵਜ਼ੇ ਦੀ ਸ਼ਰਤ ਰੱਖ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਕੰਮ ਦੇ ਆਮ ਘੰਟੇ 40 ਘੰਟੇ ਪ੍ਰਤੀ ਹਫ਼ਤਾ ਹੋਣਗੇ ਅਤੇ ਵਾਧੂ ਕੰਮ ਦੇ ਬਦਲੇ ਛੁੱਟੀ ਦਿੱਤੀ ਜਾਵੇਗੀ।"
        }
    },
    "tenant_repairs": {
        "en_simple": {
            "title": "All structural and major repairs pushed to tenant",
            "why": "Shifts major building structural maintenance and wear-and-tear costs onto the tenant.",
            "ask": "Keep structural/major repairs with the landlord; tenant handles only minor internal wear.",
            "fix": "Landlord shall remain responsible for all structural, plumbing, and major exterior repairs.",
            "question": "Under standard tenancy laws, structural repairs are the owner's responsibility; can we reflect that?",
            "counter": "The Landlord shall be responsible for all structural repairs, roof, seepage, and external plumbing."
        },
        "hi": {
            "title": "मकान की सारी बड़ी मरम्मत का बोझ किराएदार पर",
            "why": "मकान की छत, संरचनात्मक टूट-फूट और सीलन का भारी खर्च भी किराएदार पर डाला गया है।",
            "ask": "बड़ी और संरचनात्मक मरम्मत की जिम्मेदारी मकान मालिक पर रखें; किराएदार केवल छोटी टूट-फूट संभाले।",
            "fix": "मकान मालिक छत, सीलन और बाहरी पाइपलाइन सहित सभी बड़ी और संरचनात्मक मरम्मत के लिए जिम्मेदार होगा।",
            "question": "किराया कानून के अनुसार संरचनात्मक मरम्मत मालिक की जिम्मेदारी होती है; क्या हम इसे स्पष्ट कर सकते हैं?",
            "counter": "मकान मालिक सभी संरचनात्मक मरम्मत, छत, रिसाव और बाहरी पाइपलाइन के रख-रखाव के लिए जिम्मेदार होगा।"
        },
        "pa": {
            "title": "ਮਕਾਨ ਦੀ ਸਾਰੀ ਵੱਡੀ ਮੁਰੰਮਤ ਕਿਰਾਏਦਾਰ ਸਿਰ",
            "why": "ਮਕਾਨ ਦੀ ਛੱਤ, ਸੀਲਣ ਅਤੇ ਵੱਡੀ ਟੁੱਟ-ਭੱਜ ਦਾ ਸਾਰਾ ਖ਼ਰਚਾ ਵੀ ਕਿਰਾਏਦਾਰ 'ਤੇ ਪਾਇਆ ਗਿਆ ਹੈ।",
            "ask": "ਵੱਡੀ ਅਤੇ ਢਾਂਚਾਗਤ ਮੁਰੰਮਤ ਦੀ ਜ਼ਿੰਮੇਵਾਰੀ ਮਕਾਨ ਮਾਲਕ ਸਿਰ ਰੱਖੋ; ਕਿਰਾਏਦਾਰ ਸਿਰਫ਼ ਨਿੱਕੀ-ਮੋਟੀ ਟੁੱਟ-ਭੱਜ ਵੇਖੇ।",
            "fix": "ਮਕਾਨ ਮਾਲਕ ਛੱਤ, ਸੀਲਣ ਅਤੇ ਬਾਹਰੀ ਪਾਈਪਾਂ ਸਮੇਤ ਸਾਰੀ ਵੱਡੀ ਮੁਰੰਮਤ ਲਈ ਜ਼ਿੰਮੇਵਾਰ ਹੋਵੇਗਾ।",
            "question": "ਕਿਰਾਏਦਾਰੀ ਕਾਨੂੰਨ ਅਨੁਸਾਰ ਵੱਡੀ ਮੁਰੰਮਤ ਮਾਲਕ ਦੀ ਜ਼ਿੰਮੇਵਾਰੀ ਹੈ; ਕੀ ਅਸੀਂ ਇਹ ਸ਼ਰਤ ਦਰੁਸਤ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਮਕਾਨ ਮਾਲਕ ਸਾਰੀ ਢਾਂਚਾਗਤ ਮੁਰੰਮਤ, ਛੱਤ ਅਤੇ ਬਾਹਰੀ ਪਾਈਪਲਾਈਨ ਦੇ ਖ਼ਰਚੇ ਲਈ ਜ਼ਿੰਮੇਵਾਰ ਹੋਵੇਗਾ।"
        }
    },
    "discretionary_pay": {
        "en_simple": {
            "title": "Bonus or variable pay is not guaranteed",
            "why": "A significant portion of your compensation is purely discretionary and can be withheld at will.",
            "ask": "Establish objective, measurable KPI targets so bonus payout is clear and predictable.",
            "fix": "Variable bonus shall be disbursed upon achieving mutually agreed, documented performance milestones.",
            "question": "Could we establish clear objective targets for the variable component so eligibility is predictable?",
            "counter": "The variable compensation shall be tied to objective performance criteria agreed upon in writing."
        },
        "hi": {
            "title": "बोनस या परिवर्तनीय वेतन की कोई गारंटी नहीं",
            "why": "सीटीसी का एक बड़ा हिस्सा पूरी तरह से कंपनी के विवेकाधिकार पर है और न देने पर आप दावा नहीं कर सकते।",
            "ask": "बोनस के लिए स्पष्ट, मापने योग्य लक्ष्य तय करें ताकि पात्रता पारदर्शी और अनुमानित हो।",
            "fix": "परिवर्तनीय बोनस पारस्परिक रूप से सहमत और लिखित प्रदर्शन लक्ष्यों को प्राप्त करने पर दिया जाएगा।",
            "question": "क्या हम परिवर्तनीय हिस्से के लिए स्पष्ट वस्तुनिष्ठ लक्ष्य तय कर सकते हैं ताकि पात्रता पारदर्शी रहे?",
            "counter": "परिवर्तनीय मुआवजा लिखित में सहमत वस्तुनिष्ठ प्रदर्शन मानदंडों से बंधा होगा।"
        },
        "pa": {
            "title": "ਬੋਨਸ ਜਾਂ ਵਾਧੂ ਤਨਖ਼ਾਹ ਦੀ ਕੋਈ ਪੱਕੀ ਗਰੰਟੀ ਨਹੀਂ",
            "why": "ਤਨਖ਼ਾਹ ਦਾ ਇੱਕ ਵੱਡਾ ਹਿੱਸਾ ਸਿਰਫ਼ ਕੰਪਨੀ ਦੀ ਮਰਜ਼ੀ 'ਤੇ ਹੈ ਅਤੇ ਕੰਪਨੀ ਇਸਨੂੰ ਕਦੇ ਵੀ ਰੋਕ ਸਕਦੀ ਹੈ।",
            "ask": "ਬੋਨਸ ਲਈ ਸਪਸ਼ਟ ਅਤੇ ਮਿਣਨਯੋਗ ਟੀਚੇ ਤੈਅ ਕਰਵਾਓ ਤਾਂ ਜੋ ਭੁਗਤਾਨ ਪੱਕਾ ਹੋਵੇ।",
            "fix": "ਬੋਨਸ ਆਪਸੀ ਸਹਿਮਤੀ ਵਾਲੇ ਲਿਖਤੀ ਕੰਮ ਦੇ ਟੀਚੇ ਪੂਰੇ ਹੋਣ 'ਤੇ ਅਦਾ ਕੀਤਾ ਜਾਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਬੋਨਸ ਲਈ ਸਪਸ਼ਟ ਟੀਚੇ ਮਿੱਥ ਸਕਦੇ ਹਾਂ ਤਾਂ ਜੋ ਭੁਗਤਾਨ ਬਾਰੇ ਕੋਈ ਭੁਲੇਖਾ ਨਾ ਰਹੇ?",
            "counter": "ਵਾਧੂ ਮੁਆਵਜ਼ਾ ਲਿਖਤੀ ਰੂਪ ਵਿੱਚ ਤੈਅ ਕੀਤੇ ਟੀਚਿਆਂ ਨਾਲ ਜੁੜਿਆ ਹੋਵੇਗਾ।"
        }
    },
    "long_probation": {
        "en_simple": {
            "title": "Long probation period",
            "why": "During probation you usually have fewer protections and can be let go more easily.",
            "ask": "Ask for 3 months, and for notice to apply during probation.",
            "fix": "The probation period shall be three (3) months, with seven (7) days' notice by either party.",
            "question": "Could we limit the probation period to three (3) months with mutual notice?",
            "counter": "The probation period shall not exceed three (3) months, subject to standard written notice."
        },
        "hi": {
            "title": "लंबी परिवीक्षा (Probation) अवधि",
            "why": "प्रोबेशन के दौरान कर्मचारी सुरक्षा और लाभ सीमित रहते हैं और नौकरी आसानी से समाप्त की जा सकती है।",
            "ask": "प्रोबेशन को 3 महीने तक सीमित करने और नोटिस अवधि लागू करने की मांग करें।",
            "fix": "परिवीक्षा अवधि तीन (3) महीने की होगी, और दोनों पक्षों द्वारा सात (7) दिनों का नोटिस देय होगा।",
            "question": "क्या हम परिवीक्षा (probation) अवधि को अधिकतम 3 महीने तक सीमित कर सकते हैं?",
            "counter": "परिवीक्षा अवधि तीन (3) महीने से अधिक नहीं होगी, जिस पर सामान्य लिखित नोटिस लागू होगा।"
        },
        "pa": {
            "title": "ਲੰਮੀ ਪਰਖ (Probation) ਮਿਆਦ",
            "why": "ਪ੍ਰੋਬੇਸ਼ਨ ਦੌਰਾਨ ਮੁਲਾਜ਼ਮ ਦੇ ਹੱਕ ਸੀਮਤ ਹੁੰਦੇ ਹਨ ਅਤੇ ਨੌਕਰੀ ਖ਼ਤਮ ਹੋਣ ਦਾ ਖ਼ਤਰਾ ਜ਼ਿਆਦਾ ਹੁੰਦਾ ਹੈ।",
            "ask": "ਪ੍ਰੋਬੇਸ਼ਨ ਨੂੰ 3 ਮਹੀਨਿਆਂ ਤੱਕ ਸੀਮਤ ਕਰੋ ਅਤੇ ਨੋਟਿਸ ਦੀ ਸ਼ਰਤ ਰੱਖੋ।",
            "fix": "ਪ੍ਰੋਬੇਸ਼ਨ ਦੀ ਮਿਆਦ ਤਿੰਨ (3) ਮਹੀਨੇ ਹੋਵੇਗੀ, ਜਿਸ ਦੌਰਾਨ 7 ਦਿਨਾਂ ਦਾ ਨੋਟਿਸ ਲਾਗੂ ਹੋਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਪ੍ਰੋਬੇਸ਼ਨ ਦਾ ਸਮਾਂ ਵੱਧ ਤੋਂ ਵੱਧ 3 ਮਹੀਨੇ ਤੱਕ ਸੀਮਤ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਪ੍ਰੋਬੇਸ਼ਨ ਦੀ ਮਿਆਦ 3 ਮਹੀਨਿਆਂ ਤੋਂ ਵੱਧ ਨਹੀਂ ਹੋਵੇਗੀ ਅਤੇ ਦੋਵਾਂ ਲਈ ਲਿਖਤੀ ਨੋਟਿਸ ਲਾਜ਼ਮੀ ਹੋਵੇਗਾ।"
        }
    },
    "long_lock_in": {
        "en_simple": {
            "title": "Long lock-in period",
            "why": "You cannot leave early without paying rent for the rest of the lock-in.",
            "ask": "Ask for 6 months at most, with the deposit returned in full after it.",
            "fix": "The lock-in period shall be six (6) months. After that, either party may terminate on one (1) month's notice.",
            "question": "Could we shorten the lock-in period to 6 months, after which either party may terminate with 1 month notice?",
            "counter": "The lock-in period shall be six (6) months from commencement, after which standard 30-day notice applies."
        },
        "hi": {
            "title": "लंबी लॉक-इन अवधि (Long Lock-in)",
            "why": "लॉक-इन के दौरान आप बिना शेष अवधि का पूरा किराया चुकाए घर खाली नहीं कर सकते।",
            "ask": "लॉक-इन को अधिकतम 6 महीने करने और उसके बाद 1 महीने के नोटिस पर निकासी की मांग करें।",
            "fix": "लॉक-इन अवधि छह (6) महीने की होगी। उसके बाद कोई भी पक्ष एक महीने के नोटिस पर अनुबंध समाप्त कर सकता है।",
            "question": "क्या हम लॉक-इन अवधि को 6 महीने तक सीमित कर सकते हैं, जिसके बाद 1 महीने के नोटिस पर अनुबंध समाप्त हो सके?",
            "counter": "लॉक-इन अवधि प्रारंभ से छह (6) महीने होगी, जिसके बाद सामान्य 30 दिनों का नोटिस लागू होगा।"
        },
        "pa": {
            "title": "ਲੰਮੀ ਲਾਕ-ਇਨ ਮਿਆਦ (Long Lock-in)",
            "why": "ਲਾਕ-ਇਨ ਦੌਰਾਨ ਤੁਸੀਂ ਬਾਕੀ ਮਹੀਨਿਆਂ ਦਾ ਕਿਰਾਇਆ ਦਿੱਤੇ ਬਿਨਾਂ ਮਕਾਨ ਨਹੀਂ ਛੱਡ ਸਕਦੇ।",
            "ask": "ਲਾਕ-ਇਨ ਵੱਧ ਤੋਂ ਵੱਧ 6 ਮਹੀਨੇ ਤੱਕ ਸੀਮਤ ਕਰੋ ਅਤੇ 1 ਮਹੀਨੇ ਦੇ ਨੋਟਿਸ 'ਤੇ ਛੱਡਣ ਦੀ ਇਜਾਜ਼ਤ ਮੰਗੋ।",
            "fix": "ਲਾਕ-ਇਨ ਮਿਆਦ ਛੇ (6) ਮਹੀਨੇ ਹੋਵੇਗੀ। ਉਸ ਤੋਂ ਬਾਅਦ ਕੋਈ ਵੀ ਧਿਰ ਇੱਕ ਮਹੀਨੇ ਦਾ ਨੋਟਿਸ ਦੇ ਕੇ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ।",
            "question": "ਕੀ ਅਸੀਂ ਲਾਕ-ਇਨ ਸਮਾਂ 6 ਮਹੀਨੇ ਕਰ ਸਕਦੇ ਹਾਂ ਜਿਸ ਤੋਂ ਬਾਅਦ 1 ਮਹੀਨੇ ਦੇ ਨੋਟਿਸ 'ਤੇ ਮਕਾਨ ਖਾਲੀ ਕੀਤਾ ਜਾ ਸਕੇ?",
            "counter": "ਲਾਕ-ਇਨ ਦੀ ਮਿਆਦ ਛੇ (6) ਮਹੀਨੇ ਹੋਵੇਗੀ, ਜਿਸ ਤੋਂ ਬਾਅਦ 30 ਦਿਨਾਂ ਦਾ ਨੋਟਿਸ ਲਾਗੂ ਹੋਵੇਗਾ।"
        }
    },
    "slow_payment": {
        "en_simple": {
            "title": "Slow payment terms",
            "why": "You wait a long time for your money while you carry the costs.",
            "ask": "Ask for payment within 15 days, with part of the fee upfront.",
            "fix": "Invoices are payable within fifteen (15) days. Fifty percent (50%) of the fee is payable in advance.",
            "question": "Could we agree on payment terms of 15 to 30 days from invoice date, with an advance deposit?",
            "counter": "Invoices shall be payable within fifteen (15) days of receipt, with 30% advance deposit upon signing."
        },
        "hi": {
            "title": "भुगतान में बहुत अधिक देरी (Slow Payment)",
            "why": "काम पूरा होने के बाद भी आपको अपने पैसों के लिए लंबा इंतजार करना पड़ता है।",
            "ask": "बिल प्राप्ति के 15 दिनों के भीतर भुगतान और काम शुरू करने से पहले अग्रिम राशि मांगें।",
            "fix": "इनवॉइस प्राप्ति के 15 दिनों के भीतर भुगतान किया जाएगा। पचास प्रतिशत (50%) राशि अग्रिम देय होगी।",
            "question": "क्या हम इनवॉइस मिलने के 15 दिनों के भीतर भुगतान और एक अग्रिम राशि तय कर सकते हैं?",
            "counter": "इनवॉइस प्राप्ति के 15 दिनों के भीतर देय होगी, और 30% अग्रिम भुगतान अनुबंध पर हस्ताक्षर के साथ किया जाएगा।"
        },
        "pa": {
            "title": "ਪੈਸਿਆਂ ਦੇ ਭੁਗਤਾਨ ਵਿੱਚ ਦੇਰੀ (Slow Payment)",
            "why": "ਕੰਮ ਹੋਣ ਦੇ ਬਾਵਜੂਦ ਤੁਹਾਨੂੰ ਆਪਣੀ ਮਿਹਨਤ ਦੇ ਪੈਸਿਆਂ ਲਈ ਲੰਮਾ ਇੰਤਜ਼ਾਰ ਕਰਨਾ ਪਵੇਗਾ।",
            "ask": "ਬਿੱਲ ਮਿਲਣ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਭੁਗਤਾਨ ਅਤੇ ਪੇਸ਼ਗੀ ਰਕਮ ਦੀ ਮੰਗ ਕਰੋ।",
            "fix": "ਇਨਵੌਇਸ ਮਿਲਣ ਦੇ ਪੰਦਰਾਂ (15) ਦਿਨਾਂ ਅੰਦਰ ਭੁਗਤਾਨ ਕੀਤਾ ਜਾਵੇਗਾ। 50% ਰਕਮ ਪਹਿਲਾਂ ਦੇਣੀ ਹੋਵੇਗੀ।",
            "question": "ਕੀ ਅਸੀਂ ਬਿੱਲ ਮਿਲਣ ਦੇ 15 ਦਿਨਾਂ ਅੰਦਰ ਭੁਗਤਾਨ ਅਤੇ ਪੇਸ਼ਗੀ ਰਕਮ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਇਨਵੌਇਸ ਮਿਲਣ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਭੁਗਤਾਨ ਲਾਜ਼ਮੀ ਹੋਵੇਗਾ ਅਤੇ 30% ਪੇਸ਼ਗੀ ਰਕਮ ਦਸਤਖ਼ਤ ਸਮੇਂ ਮਿਲੇਗੀ।"
        }
    },
    "short_vacate": {
        "en_simple": {
            "title": "Very short time to move out",
            "why": "You may have only days to find a new home.",
            "ask": "Ask for at least 30 days' notice.",
            "fix": "The Tenant shall vacate within thirty (30) days of a written notice of termination.",
            "question": "Could we ensure at least 30 days' notice before vacating the premises?",
            "counter": "The Tenant shall be provided at least thirty (30) days' written notice prior to vacating."
        },
        "hi": {
            "title": "मकान खाली करने के लिए बहुत कम समय",
            "why": "मकान खाली करने के लिए बहुत कम समय दिया गया है, जिससे नया घर ढूंढना मुश्किल हो सकता है।",
            "ask": "मकान खाली करने के लिए कम से कम 30 दिनों के लिखित नोटिस की मांग करें।",
            "fix": "किराएदार समाप्ति के लिखित नोटिस के तीस (30) दिनों के भीतर परिसर खाली करेगा।",
            "question": "क्या हम परिसर खाली करने से पहले कम से कम 30 दिनों का पूर्व लिखित नोटिस सुनिश्चित कर सकते हैं?",
            "counter": "किराएदार को परिसर खाली करने के लिए कम से कम तीस (30) दिनों का पूर्व लिखित नोटिस दिया जाएगा।"
        },
        "pa": {
            "title": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਲਈ ਬਹੁਤ ਘੱਟ ਸਮਾਂ",
            "why": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਲਈ ਬਹੁਤ ਘੱਟ ਦਿਨ ਦਿੱਤੇ ਗਏ ਹਨ, ਜਿਸ ਨਾਲ ਨਵਾਂ ਘਰ ਲੱਭਣਾ ਔਖਾ ਹੋ ਜਾਵੇਗਾ।",
            "ask": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਲਈ ਘੱਟੋ-ਘੱਟ 30 ਦਿਨਾਂ ਦੇ ਲਿਖਤੀ ਨੋਟਿਸ ਦੀ ਮੰਗ ਕਰੋ।",
            "fix": "ਕਿਰਾਏਦਾਰ ਸਮਝੌਤਾ ਖ਼ਤਮ ਹੋਣ ਦੇ ਲਿਖਤੀ ਨੋਟਿਸ ਤੋਂ ਬਾਅਦ ਤੀਹ (30) ਦਿਨਾਂ ਅੰਦਰ ਮਕਾਨ ਖਾਲੀ ਕਰੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਘੱਟੋ-ਘੱਟ 30 ਦਿਨਾਂ ਦਾ ਅਗਾਊਂ ਨੋਟਿਸ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਕਿਰਾਏਦਾਰ ਨੂੰ ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਲਈ ਘੱਟੋ-ਘੱਟ 30 ਦਿਨਾਂ ਦਾ ਅਗਾਊਂ ਲਿਖਤੀ ਨੋਟਿਸ ਦਿੱਤਾ ਜਾਵੇਗਾ।"
        }
    },
    "no_notice": {
        "en_simple": {
            "title": "No notice period stated",
            "why": "Without a written notice period, either side can walk away suddenly.",
            "ask": "Ask them to add a notice period for both sides.",
            "fix": "Either party may terminate this agreement by giving thirty (30) days' prior written notice.",
            "question": "Could we add a clear 30-day mutual notice period for termination?",
            "counter": "Either party may terminate this agreement upon thirty (30) days' advance written notice."
        },
        "hi": {
            "title": "अनुबंध में नोटिस अवधि का अभाव",
            "why": "लिखित नोटिस अवधि न होने से कोई भी पक्ष अचानक अनुबंध समाप्त कर सकता है।",
            "ask": "दोनों पक्षों के लिए स्पष्ट 30 दिनों की नोटिस अवधि जोड़ने की मांग करें।",
            "fix": "कोई भी पक्ष तीस (30) दिनों का पूर्व लिखित नोटिस देकर इस समझौते को समाप्त कर सकता है।",
            "question": "क्या हम समझौते में दोनों पक्षों के लिए 30 दिनों की स्पष्ट नोटिस अवधि जोड़ सकते हैं?",
            "counter": "कोई भी पक्ष 30 दिनों का अग्रिम लिखित नोटिस देकर अनुबंध समाप्त कर सकेगा।"
        },
        "pa": {
            "title": "ਸਮਝੌਤੇ ਵਿੱਚ ਨੋਟਿਸ ਦੀ ਕੋਈ ਮਿਆਦ ਨਹੀਂ",
            "why": "ਲਿਖਤੀ ਨੋਟਿਸ ਦੀ ਮਿਆਦ ਨਾ ਹੋਣ ਕਾਰਨ ਕੋਈ ਵੀ ਧਿਰ ਅਚਾਨਕ ਕੰਮ ਜਾਂ ਮਕਾਨ ਬੰਦ ਕਰ ਸਕਦੀ ਹੈ।",
            "ask": "ਦੋਵਾਂ ਧਿਰਾਂ ਲਈ 30 ਦਿਨਾਂ ਦੇ ਨੋਟਿਸ ਦੀ ਸ਼ਰਤ ਲਿਖਵਾਓ।",
            "fix": "ਕੋਈ ਵੀ ਧਿਰ ਤੀਹ (30) ਦਿਨਾਂ ਦਾ ਅਗਾਊਂ ਲਿਖਤੀ ਨੋਟਿਸ ਦੇ ਕੇ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕਦੀ ਹੈ।",
            "question": "ਕੀ ਅਸੀਂ ਸਮਝੌਤੇ ਵਿੱਚ ਦੋਵਾਂ ਧਿਰਾਂ ਲਈ 30 ਦਿਨਾਂ ਦਾ ਸਪਸ਼ਟ ਨੋਟਿਸ ਸਮਾਂ ਸ਼ਾਮਲ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਕੋਈ ਵੀ ਧਿਰ 30 ਦਿਨਾਂ ਦਾ ਲਿਖਤੀ ਨੋਟਿਸ ਦੇ ਕੇ ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰ ਸਕੇਗੀ।"
        }
    },
    "no_payment_terms": {
        "en_simple": {
            "title": "No payment deadline stated",
            "why": "Nothing says when you will be paid.",
            "ask": "Add a payment deadline and the amount.",
            "fix": "Invoices are payable within fifteen (15) days of receipt.",
            "question": "Could we specify clear invoice payment terms, such as net 15 or 30 days from receipt?",
            "counter": "Invoices submitted by Contractor shall be paid within fifteen (15) days of receipt."
        },
        "hi": {
            "title": "भुगतान की कोई अंतिम तिथि नहीं (No Payment Deadline)",
            "why": "अनुबंध में यह स्पष्ट नहीं है कि काम पूरा होने के बाद आपको भुगतान कब मिलेगा।",
            "ask": "भुगतान की स्पष्ट अंतिम तारीख और समय-सीमा (जैसे इनवॉइस के 15 दिन) जोड़ने की मांग करें।",
            "fix": "इनवॉइस प्राप्त होने के पंद्रह (15) दिनों के भीतर भुगतान किया जाएगा।",
            "question": "क्या हम इनवॉइस मिलने के 15 दिनों के भीतर भुगतान की स्पष्ट समय-सीमा तय कर सकते हैं?",
            "counter": "ठेकेदार द्वारा प्रस्तुत सभी इनवॉइस का भुगतान प्राप्ति के 15 दिनों के भीतर किया जाएगा।"
        },
        "pa": {
            "title": "ਭੁਗਤਾਨ ਦੀ ਕੋਈ ਆਖ਼ਰੀ ਮਿਤੀ ਨਹੀਂ (No Payment Deadline)",
            "why": "ਸਮਝੌਤੇ ਵਿੱਚ ਇਹ ਨਹੀਂ ਲਿਖਿਆ ਕਿ ਕੰਮ ਹੋਣ ਤੋਂ ਬਾਅਦ ਤੁਹਾਨੂੰ ਪੈਸੇ ਕਦੋਂ ਮਿਲਣਗੇ।",
            "ask": "ਭੁਗਤਾਨ ਦੀ ਪੱਕੀ ਮਿਤੀ (ਜਿਵੇਂ ਬਿੱਲ ਮਿਲਣ ਦੇ 15 ਦਿਨ ਅੰਦਰ) ਲਿਖਵਾਓ।",
            "fix": "ਇਨਵੌਇਸ ਮਿਲਣ ਦੇ ਪੰਦਰਾਂ (15) ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਭੁਗਤਾਨ ਕੀਤਾ ਜਾਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਬਿੱਲ ਮਿਲਣ ਦੇ 15 ਦਿਨਾਂ ਅੰਦਰ ਭੁਗਤਾਨ ਦੀ ਪੱਕੀ ਸਮਾਂ-ਸੀਮਾ ਤੈਅ ਕਰ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਠੇਕੇਦਾਰ ਦੇ ਸਾਰੇ ਬਿੱਲਾਂ ਦਾ ਭੁਗਤਾਨ ਮਿਲਣ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਲਾਜ਼ਮੀ ਹੋਵੇਗਾ।"
        }
    },
    "no_refund_terms": {
        "en_simple": {
            "title": "Deposit refund timeline missing",
            "why": "The contract mentions a deposit but does not say when or how it comes back.",
            "ask": "Add a refund deadline.",
            "fix": "The security deposit shall be refunded within fifteen (15) days of vacating.",
            "question": "Could we specify a clear deadline for the security deposit refund, such as 15 days after vacating?",
            "counter": "The security deposit shall be refunded in full within fifteen (15) days of handover."
        },
        "hi": {
            "title": "सुरक्षा जमा वापसी की समय-सीमा गायब",
            "why": "अनुबंध में सुरक्षा जमा का उल्लेख है लेकिन यह नहीं बताया गया कि यह कब और कैसे वापस किया जाएगा।",
            "ask": "परिसर खाली करने के 15 दिनों के भीतर रिफंड की स्पष्ट समय-सीमा जोड़ने की मांग करें।",
            "fix": "परिसर खाली करने के पंद्रह (15) दिनों के भीतर सुरक्षा जमा वापस कर दी जाएगी।",
            "question": "क्या हम परिसर खाली करने के 15 दिनों के भीतर सुरक्षा जमा की पूर्ण वापसी की समय-सीमा तय कर सकते हैं?",
            "counter": "परिसर खाली करने और चाबियां सौंपने के 15 दिनों के भीतर सुरक्षा जमा वापस कर दी जाएगी।"
        },
        "pa": {
            "title": "ਸਕਿਓਰਿਟੀ ਰਕਮ ਵਾਪਸੀ ਦੀ ਕੋਈ ਮਿਆਦ ਨਹੀਂ",
            "why": "ਸਮਝੌਤੇ ਵਿੱਚ ਡਿਪਾਜ਼ਿਟ ਦਾ ਜ਼ਿਕਰ ਹੈ ਪਰ ਇਹ ਨਹੀਂ ਦੱਸਿਆ ਕਿ ਇਹ ਕਦੋਂ ਅਤੇ ਕਿਵੇਂ ਵਾਪਸ ਮਿਲੇਗਾ।",
            "ask": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਦੇ 15 ਦਿਨਾਂ ਅੰਦਰ ਵਾਪਸੀ ਦੀ ਸਪਸ਼ਟ ਸ਼ਰਤ ਸ਼ਾਮਲ ਕਰਵਾਓ।",
            "fix": "ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਦੇ ਪੰਦਰਾਂ (15) ਦਿਨਾਂ ਅੰਦਰ ਸਕਿਓਰਿਟੀ ਡਿਪਾਜ਼ਿਟ ਵਾਪਸ ਕੀਤਾ ਜਾਵੇਗਾ।",
            "question": "ਕੀ ਅਸੀਂ ਮਕਾਨ ਖਾਲੀ ਕਰਨ ਦੇ 15 ਦਿਨਾਂ ਅੰਦਰ ਸਕਿਓਰਿਟੀ ਰਕਮ ਵਾਪਸ ਕਰਨ ਦੀ ਪੱਕੀ ਸ਼ਰਤ ਜੋੜ ਸਕਦੇ ਹਾਂ?",
            "counter": "ਮਕਾਨ ਦੀਆਂ ਚਾਬੀਆਂ ਸੌਂਪਣ ਦੇ 15 ਦਿਨਾਂ ਦੇ ਅੰਦਰ ਸਕਿਓਰਿਟੀ ਰਕਮ ਪੂਰੀ ਵਾਪਸ ਕੀਤੀ ਜਾਵੇਗੀ।"
        }
    }
}

VERDICTS = {
    "Looks reasonably safe": {
        "en_simple": "Looks reasonably safe to sign",
        "hi": "हस्ताक्षर के लिए काफी सुरक्षित लगता है",
        "pa": "ਦਸਤਖ਼ਤ ਕਰਨ ਲਈ ਕਾਫ਼ੀ ਸੁਰੱਖਿਅਤ ਲੱਗਦਾ ਹੈ"
    },
    "Negotiate before you sign": {
        "en_simple": "Negotiate these points before you sign",
        "hi": "हस्ताक्षर करने से पहले इन शर्तों पर बातचीत करें",
        "pa": "ਦਸਤਖ਼ਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਇਹਨਾਂ ਸ਼ਰਤਾਂ 'ਤੇ ਗੱਲਬਾਤ ਕਰੋ"
    },
    "Risky. Do not sign as it is": {
        "en_simple": "High risk. Do not sign this in its current form",
        "hi": "जोखिम भरा। इस रूप में हस्ताक्षर बिल्कुल न करें",
        "pa": "ਜੋਖਮ ਭਰਿਆ। ਇਸ ਹਾਲਤ ਵਿੱਚ ਦਸਤਖ਼ਤ ਨਾ ਕਰੋ"
    },
    "Do not sign this": {
        "en_simple": "Severe risk. Do not sign this contract",
        "hi": "गंभीर जोखिम। इस अनुबंध पर हस्ताक्षर न करें",
        "pa": "ਗੰਭੀਰ ਖ਼ਤਰਾ। ਇਸ ਸਮਝੌਤੇ 'ਤੇ ਦਸਤਖ਼ਤ ਨਾ ਕਰੋ"
    }
}


def translate_finding(finding: dict, lang: str) -> dict:
    """Returns finding details translated into the target language."""
    if lang == "en" or not lang:
        return finding

    rule_id = finding.get("rule_id", "")
    t_dict = RULE_TRANSLATIONS.get(rule_id, {}).get(lang)

    out = dict(finding)
    if t_dict:
        out["title"] = t_dict.get("title", finding.get("title"))
        out["why"] = t_dict.get("why", finding.get("why"))
        out["ask"] = t_dict.get("ask", finding.get("ask"))
        out["fix"] = t_dict.get("fix", finding.get("fix"))

    if "negotiation" in out and isinstance(out["negotiation"], dict):
        neg = dict(out["negotiation"])
        if t_dict and "question" in t_dict:
            neg["question_to_ask"] = t_dict["question"]
        elif lang == "hi":
            neg["question_to_ask"] = f"क्या हम इस शर्त पर पुनर्विचार करके इसे संतुलित बना सकते हैं? विशेष रूप से: {out.get('ask', '')}"
        elif lang == "pa":
            neg["question_to_ask"] = f"ਕੀ ਅਸੀਂ ਇਸ ਸ਼ਰਤ 'ਤੇ ਮੁੜ ਵਿਚਾਰ ਕਰਕੇ ਇਸਨੂੰ ਸੰਤੁਲਿਤ ਬਣਾ ਸਕਦੇ ਹਾਂ? ਖ਼ਾਸ ਕਰਕੇ: {out.get('ask', '')}"

        if t_dict and "counter" in t_dict:
            neg["primary_counter_wording"] = t_dict["counter"]
        elif t_dict and "fix" in t_dict:
            neg["primary_counter_wording"] = t_dict["fix"]
        out["negotiation"] = neg

    if "uncertainty" in out and isinstance(out["uncertainty"], dict):
        unc = dict(out["uncertainty"])
        if unc.get("is_ambiguous"):
            if lang == "hi":
                unc["uncertainty_badge"] = "जांच आवश्यक"
            elif lang == "pa":
                unc["uncertainty_badge"] = "ਜਾਂਚ ਦੀ ਲੋੜ"
        out["uncertainty"] = unc

    return out


def simplify_clause_text(title: str, text: str, lang: str) -> dict:
    """Provides plain-language simplification and regional summary for any contract clause."""
    t_lower = text.lower()

    if lang == "hi":
        topic = "अनुबंध खंड (Clause)"
        summary = "यह धारा आपके अधिकारों और जिम्मेदारियों को तय करती है।"
        if "terminat" in t_lower or "notice" in t_lower:
            topic = "समाप्ति एवं नोटिस (Termination & Notice)"
            summary = "यह बताता है कि अनुबंध कैसे समाप्त किया जा सकता है और कितना नोटिस देना आवश्यक है।"
        elif "pay" in t_lower or "salary" in t_lower or "rent" in t_lower or "fee" in t_lower:
            topic = "भुगतान एवं किराया (Payment & Compensation)"
            summary = "यह भुगतान की राशि, देय तिथि और शुल्क की शर्तें तय करता है।"
        elif "deposit" in t_lower:
            topic = "सुरक्षा जमा (Security Deposit)"
            summary = "यह सुरक्षा जमा की राशि, रख-रखाव और वापसी के नियम तय करता है।"
        elif "non-compete" in t_lower or "competitor" in t_lower:
            topic = "प्रतियोगिता पर रोक (Non-Compete)"
            summary = "यह प्रतियोगी फर्मों में काम करने पर प्रतिबंध लगाता है।"
        elif "confidential" in t_lower:
            topic = "गोपनीयता (Confidentiality)"
            summary = "यह व्यावसायिक और व्यक्तिगत जानकारी गुप्त रखने का निर्देश देता है।"
        elif "liabilit" in t_lower or "indemnif" in t_lower:
            topic = "देनदारी एवं नुकसान (Liability & Indemnity)"
            summary = "यह तय करता है कि विवाद या नुकसान होने पर कानूनी और आर्थिक जिम्मेदारी किसकी होगी।"

        return {
            "lang": lang,
            "topic": topic,
            "summary": summary,
            "plain_takeaway": f"मुख्य बिंदु: {summary}"
        }

    elif lang == "pa":
        topic = "ਸਮਝੌਤੇ ਦੀ ਧਾਰਾ (Clause)"
        summary = "ਇਹ ਧਾਰਾ ਤੁਹਾਡੇ ਹੱਕਾਂ ਅਤੇ ਜ਼ਿੰਮੇਵਾਰੀਆਂ ਨੂੰ ਤੈਅ ਕਰਦੀ ਹੈ।"
        if "terminat" in t_lower or "notice" in t_lower:
            topic = "ਸਮਝੌਤਾ ਖ਼ਤਮ ਕਰਨਾ ਅਤੇ ਨੋਟਿਸ (Termination & Notice)"
            summary = "ਇਹ ਦੱਸਦਾ ਹੈ ਕਿ ਸਮਝੌਤਾ ਕਿਵੇਂ ਖ਼ਤਮ ਹੋਵੇਗਾ ਅਤੇ ਕਿੰਨੇ ਦਿਨ ਪਹਿਲਾਂ ਨੋਟਿਸ ਦੇਣਾ ਪਵੇਗਾ।"
        elif "pay" in t_lower or "salary" in t_lower or "rent" in t_lower or "fee" in t_lower:
            topic = "ਭੁਗਤਾਨ ਅਤੇ ਕਿਰਾਇਆ (Payment & Compensation)"
            summary = "ਇਹ ਪੈਸਿਆਂ ਦੀ ਰਕਮ, ਦੇਣ ਦੀ ਮਿਤੀ ਅਤੇ ਫੀਸ ਦੀਆਂ ਸ਼ਰਤਾਂ ਤੈਅ ਕਰਦਾ ਹੈ।"
        elif "deposit" in t_lower:
            topic = "ਸਕਿਓਰਿਟੀ ਡਿਪਾਜ਼ਿਟ (Security Deposit)"
            summary = "ਇਹ ਸਕਿਓਰਿਟੀ ਰਕਮ ਦੀ ਵਾਪਸੀ ਅਤੇ ਨਿਯਮਾਂ ਬਾਰੇ ਦੱਸਦਾ ਹੈ।"
        elif "non-compete" in t_lower or "competitor" in t_lower:
            topic = "ਮੁਕਾਬਲੇਬਾਜ਼ ਕੋਲ ਕੰਮ 'ਤੇ ਰੋਕ (Non-Compete)"
            summary = "ਇਹ ਦੂਜੀਆਂ ਸਮਾਨ ਕੰਪਨੀਆਂ ਕੋਲ ਕੰਮ ਕਰਨ 'ਤੇ ਪਾਬੰਦੀ ਲਗਾਉਂਦਾ ਹੈ।"
        elif "confidential" in t_lower:
            topic = "ਗੁਪਤਤਾ (Confidentiality)"
            summary = "ਇਹ ਕੰਪਨੀ ਜਾਂ ਮਾਲਕ ਦੀ ਜਾਣਕਾਰੀ ਗੁਪਤ ਰੱਖਣ ਦਾ ਹੁਕਮ ਦਿੰਦਾ ਹੈ।"
        elif "liabilit" in t_lower or "indemnif" in t_lower:
            topic = "ਦੇਣਦਾਰੀ ਅਤੇ ਹਰਜਾਨਾ (Liability & Indemnity)"
            summary = "ਇਹ ਤੈਅ ਕਰਦਾ ਹੈ ਕਿ ਨੁਕਸਾਨ ਦੀ ਸੂਰਤ ਵਿੱਚ ਕੌਣ ਜ਼ਿੰਮੇਵਾਰ ਹੋਵੇਗਾ।"

        return {
            "lang": lang,
            "topic": topic,
            "summary": summary,
            "plain_takeaway": f"ਮੁੱਖ ਨੁਕਤਾ: {summary}"
        }

    else:  # en_simple
        simplified_text = text
        replacements = [
            (r"\bhereinafter\s+referred\s+to\s+as\b", "called"),
            (r"\bnotwithstanding\s+anything\s+contained\s+herein\b", "regardless of what else is written here"),
            (r"\bindemnify\s+and\s+hold\s+harmless\b", "protect and pay for losses of"),
            (r"\bforthwith\b", "immediately"),
            (r"\bliquidated\s+damages\b", "agreed penalty amount"),
            (r"\bsole\s+and\s+absolute\s+discretion\b", "unilateral choice"),
            (r"\bmutually\s+agreeable\b", "agreed by both"),
            (r"\btenancy\s+in\s+respect\s+of\b", "rental of"),
            (r"\bshall\s+be\s+entitled\s+to\b", "can"),
            (r"\bin\s+lieu\s+thereof\b", "instead")
        ]
        for pat, rep in replacements:
            simplified_text = re.sub(pat, rep, simplified_text, flags=re.I)

        return {
            "lang": "en_simple",
            "topic": title or "Contract Clause",
            "summary": "Rewritten in plain 8th-grade conversational English without archaic legalese.",
            "simplified_text": simplified_text
        }


def translate_report_payload(report: dict, lang: str) -> dict:
    """Translates high-level report metadata and findings list into the requested language."""
    if lang == "en" or not lang:
        return report

    translated_findings = [translate_finding(f, lang) for f in report.get("findings", [])]
    translated_verdict = VERDICTS.get(report.get("verdict"), {}).get(lang, report.get("verdict"))

    out = dict(report)
    out["findings"] = translated_findings
    out["verdict"] = translated_verdict
    out["lang"] = lang
    out["lang_name"] = LANG_NAMES.get(lang, lang)

    if "pack" in out and isinstance(out["pack"], dict):
        pack = dict(out["pack"])
        pack["items"] = [translate_finding(item, lang) for item in pack.get("items", [])]
        out["pack"] = pack

    return out
