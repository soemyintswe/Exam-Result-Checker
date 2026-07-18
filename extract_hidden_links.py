import requests
import re
from bs4 import BeautifulSoup

def extract_hidden_info(url):
    print(f"🔍 ဝက်ဘ်ဆိုက်ထဲက ပုန်းကွယ်နေသော အချက်အလက်များကို ရှာဖွေနေပါသည်...\n")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        html_content = response.text
        
        # ၁။ ဝက်ဘ်ဆိုက်ထဲမှာ ပါဝင်သမျှ Link (URLs) အားလုံးကို ရှာခြင်း
        print("=== (၁) ဝက်ဘ်ဆိုက် Code ထဲတွင် ကြိုတင်ထည့်ထားသော Link များ ===")
        soup = BeautifulSoup(html_content, 'html.parser')
        links = set()
        
        # href ပါသော tag များ ရှာခြင်း
        for a in soup.find_all(['a', 'link', 'script'], href=True):
            links.add(a['href'])
        for s in soup.find_all('script', src=True):
            links.add(s['src'])
            
        # စာသားထဲက http သို့မဟုတ် https ပါတာတွေကို ပုံသေနည်း (Regex) ဖြင့် ထပ်ရှာခြင်း
        raw_links = re.findall(r'(https?://[^\s"\'>]+)', html_content)
        for rl in raw_links:
            links.add(rl)
            
        # ရလဒ်များကို စစ်ထုတ်ပြသခြင်း
        found_any = False
        for link in links:
            # dme.gov.mm ပါဝင်သော link များကို ဦးစားပေးပြသမည်
            if "dme.gov.mm" in link or "result" in link:
                print(f"   🔗 တွေ့ရှိသည့် Link: {link}")
                found_any = True
                
        if not found_any:
            print("   ➜ DME နှင့် သက်ဆိုင်သော ကြိုတင်ချိတ်ဆက်မှု Link ရှာမတွေ့ပါ။")
            
        # ၂။ ကွန်ပျူတာသမားများ ရေးလေ့ရှိသည့် JavaScript စာသားများကို ရှာဖွေခြင်း
        print("\n=== (၂) ပုန်းကွယ်နေနိုင်သော JavaScript စာသားများ (Keywords) ===")
        keywords = ["api", "result2026", "redirect", "window.location", "fetch", "submit"]
        for kw in keywords:
            if kw in html_content.lower():
                print(f"   ✨ Code ထဲတွင် '{kw}' ဆိုသည့် စာသား သုံးထားသည်ကို တွေ့ရပါသည် တန်ဖိုးရှိနိုင်ပါသည်။")
                
    except Exception as e:
        print(f"❌ Error တက်သွားပါသည်: {e}")

if __name__ == "__main__":
    target_url = "https://result.dme.gov.mm"
    extract_hidden_info(target_url)