from datetime import date
from pathlib import Path

IDEAS = [
    {
        "topic": "A tiny shop owner's clever idea",
        "hook_hi": "एक छोटी-सी तरकीब ने दुकानदार का दिन बदल दिया!",
        "hook_en": "One tiny idea changed this shop owner's day!",
        "story_hi": "एक दुकानदार रोज़ सामान ढूँढने में समय गंवाता था। उसने हर चीज़ पर साफ़ लेबल लगाया। अब सामान जल्दी मिलता है और ग्राहक भी खुश रहते हैं।",
        "story_en": "A shopkeeper wasted time searching for products. He labelled every shelf clearly. Now he finds items faster and customers are happier.",
        "cta_hi": "ऐसी और छोटी बिज़नेस टिप्स के लिए जुड़े रहें।",
        "cta_en": "Follow for more simple business tips."
    },
    {
        "topic": "The honest friend",
        "hook_hi": "जब दोस्त ने सच बोला, सब बदल गया!",
        "hook_en": "Everything changed when a friend told the truth!",
        "story_hi": "दो दोस्तों ने एक छोटा प्रोजेक्ट बनाया। एक गलती छिपाना चाहता था, लेकिन दूसरे ने प्यार से सच बताया। दोनों ने गलती सुधारी और बेहतर काम किया।",
        "story_en": "Two friends built a small project. One wanted to hide a mistake, but the other spoke honestly. They fixed it together and made the project better.",
        "cta_hi": "आपके हिसाब से सच्ची दोस्ती में क्या ज़रूरी है?",
        "cta_en": "What matters most in a true friendship?"
    },
    {
        "topic": "A 20-second useful habit",
        "hook_hi": "ये छोटी आदत आपका समय बचा सकती है!",
        "hook_en": "This tiny habit can save you time!",
        "story_hi": "रात को अगले दिन के तीन ज़रूरी काम लिख लें। सुबह शुरुआत आसान होगी और आप ज़रूरी काम भूलेंगे नहीं।",
        "story_en": "Write down three important tasks for tomorrow at night. Your morning starts more clearly and you are less likely to forget them.",
        "cta_hi": "आज ही आज़माकर देखें।",
        "cta_en": "Try it today."
    },
]

def main():
    day_index = date.today().toordinal() % len(IDEAS)
    idea = IDEAS[day_index]
    output = Path("output")
    output.mkdir(exist_ok=True)
    text = f"""# Daily Shorts Idea Pack — {date.today().isoformat()}

**Topic:** {idea['topic']}

## Hindi Short
**Hook:** {idea['hook_hi']}

**Script:** {idea['story_hi']}

**Ending:** {idea['cta_hi']}

## English Short
**Hook:** {idea['hook_en']}

**Script:** {idea['story_en']}

**Ending:** {idea['cta_en']}

## Suggested metadata
**Hindi title:** {idea['topic']} | छोटी लेकिन काम की बात #shorts
**English title:** {idea['topic']} | A Simple Story #shorts

**Description:** A short, original idea in Hindi and English. Share your thoughts in the comments.

**Hashtags:** #Shorts #HindiShorts #YouTubeShorts #Story #Motivation

## Before publishing
- [ ] Create or select a vertical 9:16 video
- [ ] Add captions and check spelling
- [ ] Use only music and visuals you have permission to use
- [ ] Review the final video
- [ ] Upload manually through YouTube Studio
"""
    (output / "daily-shorts-idea-pack.md").write_text(text, encoding="utf-8")
    print(f"Created {output / 'daily-shorts-idea-pack.md'}")

if __name__ == "__main__":
    main()
