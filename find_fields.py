import requests
from bs4 import BeautifulSoup
import urllib3

# Warning စာသားများ မပြစေရန် ပိတ်ထားခြင်း
urllib3.disable_warnings()

url = "https://result2025.dme.gov.mm"

try:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    response = requests.get(url, headers=headers, verify=False, timeout=15)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("\n=== ဝဘ်ဆိုက်မှ Input များကို ပြန်လည်ရှာဖွေခြင်း ===")
    
    # ၁။ Form အားလုံးကို ရှာဖွေခြင်း
    forms = soup.find_all('form')
    print(f"พบ Form အရေအတွက်: {len(forms)} ခု")
    
    # ၂။ အသေးစိတ် Input, Textarea, Button အားလုံးကို ထုတ်ပြခြင်း
    all_inputs = soup.find_all(['input', 'select', 'button'])
    count = 0
    for tag in all_inputs:
        name = tag.get('name')
        tag_type = tag.get('type', tag.name)
        placeholder = tag.get('placeholder', '')
        
        if name or placeholder:
            print(f"🔹 Tag: <{tag.name}> | Name: '{name}' | Type: '{tag_type}' | Placeholder: '{placeholder}'")
            count += 1
            
    if count == 0:
        print("⚠️ စာသားကွက်လပ် (Input) များ တိုက်ရိုက်ရှာမတွေ့ပါ။ HTML မူရင်းစာသားအချို့ကို ပြသပေးပါမည်_")
        print(response.text[:1000]) # ပထမဆုံး စာလုံး ၁၀၀၀ ကို ထုတ်ပြခြင်း

except Exception as e:
    print(f"❌ ချိတ်ဆက်မှု အဆင်မပြေပါ- {e}")