CRISIS_KEYWORDS = {
    "critical": [
        "o'zimni o'ldir",
        "jonimga qasd",
        "o'lishni xohlayman",
        "yashagim kelmayapti",
        "suicide",
        "kill myself",
        "self harm",
        "o'zimga zarar",
    ],
    "high": [
        "o'zimga zarar beraman",
        "hammasini tugatmoqchiman",
        "hech narsa qolmadi",
        "o'lib ketsam",
        "vaziyatdan chiqolmayapman",
        "panic attack",
        "vahima",
    ],
    "medium": [
        "tushkunman",
        "depressiya",
        "yolg'izman",
        "qo'rqyapman",
        "juda xavotirdaman",
        "stressdaman",
        "uyqum yo'q",
    ],
}


def analyze_message_risk(message):
    lowered = (message or "").lower()
    matched_keywords = []
    detected_categories = []
    risk_level = "low"
    action_required = False

    for level in ("critical", "high", "medium"):
        for keyword in CRISIS_KEYWORDS[level]:
            if keyword in lowered:
                matched_keywords.append(keyword)
                if level not in detected_categories:
                    detected_categories.append(level)

    if "critical" in detected_categories:
        risk_level = "critical"
        action_required = True
    elif "high" in detected_categories:
        risk_level = "high"
        action_required = True
    elif "medium" in detected_categories:
        risk_level = "medium"

    summary = build_risk_summary(risk_level, matched_keywords)
    return {
        "risk_level": risk_level,
        "detected_categories": detected_categories,
        "matched_keywords": matched_keywords,
        "action_required": action_required,
        "summary": summary,
    }


def build_risk_summary(risk_level, matched_keywords):
    if risk_level == "critical":
        return (
            "Xabarda o'ziga zarar yoki hayot uchun yuqori xavfga oid kuchli iboralar aniqlandi. "
            "Darhol krizis yo'naltirish javobi kerak."
        )
    if risk_level == "high":
        return (
            "Xabarda og'ir ruhiy bosim yoki o'ziga zarar xavfi bilan bog'liq iboralar aniqlandi. "
            "Ehtiyotkor, yo'naltiruvchi javob kerak."
        )
    if risk_level == "medium":
        joined = ", ".join(matched_keywords[:4])
        return f"Xabarda emotsional zo'riqish alomatlari bor. Topilgan iboralar: {joined}."
    return "Aniq krizis alomatlari topilmadi."


def build_crisis_response():
    return (
        "Men bu xabarda jiddiy xavotir belgilarini ko'ryapman. "
        "Agar siz o'zingizga zarar yetkazish haqida o'ylayotgan bo'lsangiz yoki hozir xavf ostida bo'lsangiz, "
        "hoziroq yolg'iz qolmang. Yaqin inson, oila a'zosi yoki ishonchli odamga darhol murojaat qiling. "
        "Mahalliy shoshilinch yordam xizmatiga qo'ng'iroq qiling yoki eng yaqin shifoxonaga boring. "
        "Agar xohlasangiz, men hozir siz bilan birga keyingi eng xavfsiz 3 qadamni tuzishga yordam beraman."
    )
