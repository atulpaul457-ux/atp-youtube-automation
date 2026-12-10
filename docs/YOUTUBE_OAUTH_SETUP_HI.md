# YouTube Upload Setup (Hindi) — बिना Debit Card

इस repository में वीडियो बनाना GitHub Actions पर चलता है। YouTube पर upload करने के लिए Google OAuth अनुमति जरूरी है। YouTube Data API के सामान्य setup में OAuth credentials बनाने के लिए billing enable करने का कोई चरण नहीं है; official setup guide में project, API enable और OAuth client ID दिए गए हैं। अगर Console payment method/billing अनिवार्य बताकर आगे नहीं जाने दे रहा, card न जोड़ें और रुकें।

Official docs:
- YouTube authorization: https://developers.google.com/youtube/data/guides/authentication
- YouTube API getting started: https://developers.google.com/youtube/data/getting-started

## एक बार Google Console में (channel owner द्वारा)

1. सही Google account से https://console.cloud.google.com/ खोलें।
2. नया project बनाएं या मौजूदा project चुनें।
3. API Library में YouTube Data API v3 enable करें।
4. Google Auth Platform में app branding/consent details भरें।
5. Audience में External चुनना पड़े तो अपना account Test users में जोड़ें।
6. Clients में Create Client → Desktop app चुनें और OAuth client JSON डाउनलोड करें।
7. इस JSON को सुरक्षित रखें। इसे GitHub repo, issue, chat या public file में कभी upload न करें।

Google का official Python quickstart भी Desktop app OAuth client और downloaded JSON का उपयोग करता है:
https://developers.google.com/youtube/data/quickstart/python

## GitHub Actions secret

इस repo का upload workflow YOUTUBE_TOKEN_JSON नाम का Actions secret पढ़ता है। इसमें OAuth authorized-user token JSON होना चाहिए, केवल client-secret JSON नहीं। Client secret और authorized-user token अलग चीजें हैं।

GitHub repo → Settings → Secrets and variables → Actions → New repository secret:
- Name: YOUTUBE_TOKEN_JSON
- Value: authorized-user credentials JSON (इसमें refresh_token होना चाहिए)

Token को chat में paste न करें। यदि इसे सुरक्षित तरीके से generate करना संभव न हो, upload workflow अभी configure नहीं होगा; वीडियो generation फिर भी चलता रहेगा।

## Upload test

1. Actions → Generate Daily Short Video → latest successful run खोलें और run ID copy करें।
2. Actions → Upload Latest Short to YouTube → Run workflow चुनें।
3. Source run ID डालें और visibility private रहने दें।
4. Upload के बाद YouTube Studio में video review करें।

Public upload को repo variable ALLOW_PUBLIC_UPLOAD=yes से अलग से unlock किया गया है; इसे तब तक न बदलें जब तक वीडियो, title, audience setting और channel owner approval जाँच न लें।

## ध्यान दें

- Google OAuth consent screen के Testing mode में refresh token की validity सीमित हो सकती है; बार-बार re-authorize करना पड़ सकता है।
- YouTube API quota limits लागू होती हैं।
- यह workflow automatic public posting नहीं करता; manual trigger और valid OAuth secret जरूरी हैं।
- कोई password, OTP, card number या token ChatGPT में न भेजें।
