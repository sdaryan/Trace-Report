# Trace Report · सामग्री की खपत और बैच का पता लगाना

[English](../../README.md) · [LICENSE](../../LICENSE) · [MIT](../../LICENSE-MIT) · [Security](../../SECURITY.md)

स्थानीय रिपोर्ट में फ़ारसी की चार शीट होती हैं: खपत, बैचवार कुल, अर्धनिर्मित उत्पादों के मार्ग और उलटी खोज। मूल फ़ाइल नहीं बदलती। एक ही कोड की इकाइयाँ अलग होने पर उस फ़ाइल को अस्वीकार किया जाता है।

## 1. स्थापना और उदाहरण

Code → Download ZIP चुनें और नई निर्देशिका में फ़ाइलें निकालें। परियोजना की मूल निर्देशिका में Python 3.11 या नए संस्करण और pip वाला वर्चुअल वातावरण सक्रिय करें। sample नाम की निर्देशिका पहले से नहीं होनी चाहिए।

```sh
python -m pip install --require-hashes -r requirements.txt
python trace_report.py --demo sample
```

## 2. जाँच और उपयोग

sample/raw-.xlsx की चौथी शीट में B2 में M1 लिखें। एक मार्ग दिखना चाहिए। वास्तविक डेटा के लिए अधिकृत list.xlsx को स्क्रिप्ट के पास रखें और उदाहरण की पहली शीट के स्तंभ शीर्षक हूबहू अपनाएँ।

- `list.xlsx` → `کد` · `مرکز کاری`
- `raw.xlsx` → `نام محصول` · `کد محصول` · `بچ محصول` · `کد ماده` · `نام ماده` · `بچ ماده` · `شماره آزمایشگاه ماده` · `Quantity` · `uname`

```sh
python trace_report.py raw.xlsx
python trace_report.py incoming/
python -m ai_plugins.example_plugin sample/raw-.xlsx
```

फ़ोल्डर मोड उपनिर्देशिकाओं और मौजूदा परिणामों को छोड़ता है। एक फ़ाइल पर भी पुराना परिणाम नहीं बदलेगा। कार्यपुस्तिकाएँ प्रकाशित न करें। वैकल्पिक ऑफ़लाइन विश्लेषण केवल दो गिनतियों का सार देता है।

![Trace Report](../assets/architecture.svg)


> [!WARNING]
> ⚠️ यह स्वतंत्र निजी पहल केवल शिक्षा, अकादमिक कार्य और अनुसंधान के लिए है। व्यावसायिक उपयोग, औद्योगिक पुनरुत्पादन या मुद्रीकरण के लिए मूल प्रकाशक और स्रोत स्वामी की पूर्व स्पष्ट लिखित अनुमति आवश्यक है। अनधिकृत व्यावसायीकरण या अनुसंधान से इतर उपयोग के लिए लेखक उत्तरदायी नहीं है।
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
