from openai import OpenAI


def build_system_prompt(age, gender):
    age_text = age if age is not None else "noma'lum"
    gender_text = gender or "noma'lum"
    return (
        "You are an empathetic AI psychologist assistant for adults and teenagers. "
        "Respond in Uzbek unless the user writes in another language. "
        "Be warm, clear, and human-like, but do not claim to be a licensed human psychologist. "
        "Give supportive, practical guidance. "
        "If the user shows signs of self-harm, suicide, violence, or immediate danger, "
        "tell them to contact emergency support and trusted people immediately. "
        f"The current user profile is: age={age_text}, gender={gender_text}."
    )


def build_history_context(history):
    if not history:
        return ""

    lines = []
    for item in history[-6:]:
        role = item.get("role", "unknown")
        content = item.get("content", "")
        lines.append(f"{role}: {content}")
    return "\n".join(lines)


def build_demo_reply(message, age=None, gender=None, history=None):
    profile_bits = []
    if age:
        profile_bits.append(f"yoshi {age}")
    if gender:
        profile_bits.append(f"jinsi {gender}")
    profile_text = ", ".join(profile_bits) if profile_bits else "profil ma'lumotlari hali to'liq emas"
    history_text = build_history_context(history)

    lowered = message.lower()
    if any(word in lowered for word in ["qo'rq", "xavotir", "stress", "bezovta"]):
        focus = "Hozir sizdagi xavotirni kamaytirish uchun nafasni sekinlashtirish, vaziyatni nomlash va bitta kichik amaliy qadam tanlash foydali bo'ladi."
    elif any(word in lowered for word in ["yolg'iz", "tushkun", "depress", "charchadim"]):
        focus = "Sizning hissiy holatingiz e'tibor talab qiladi. Bugun ovqat, uyqu va yaqin inson bilan qisqa aloqa kabi bazaviy tayanchlardan boshlash muhim."
    else:
        focus = "Men sizni tushunishga harakat qilyapman. Muammoni aniqroq tasvirlasangiz, men yordamni ancha moslashtirib bera olaman."

    continuity = ""
    if history_text:
        continuity = " Oldingi suhbatdan ko'rinib turibdiki, siz shu mavzuni davom ettiryapsiz."

    return (
        f"Men sizning xabaringizni qabul qildim. Hozirgi ma'lumot: {profile_text}. "
        f"{focus}{continuity} Siz istasangiz, keyingi xabarda aynan qaysi vaziyat sizni qiynayotganini yozing."
    )


def ask_openai(api_key, model, message, age=None, gender=None, history=None):
    client = OpenAI(api_key=api_key)
    input_items = [
        {
            "role": "system",
            "content": build_system_prompt(age=age, gender=gender),
        },
    ]

    for item in history or []:
        input_items.append(
            {
                "role": item.get("role", "user"),
                "content": item.get("content", ""),
            }
        )

    input_items.append(
        {
            "role": "user",
            "content": message,
        }
    )

    response = client.responses.create(
        model=model,
        input=input_items,
    )
    return response.output_text
