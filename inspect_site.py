import requests

def inspect_website(url):
    print(f"🔍 ဝက်ဘ်ဆိုက် {url} ကို စတင်စစ်ဆေးနေပါသည်...\n")
    
    try:
        # allow_redirects=True ထားခြင်းဖြင့် နောက်ကွယ်က လမ်းကြောင်းလွှဲသမျှကို လိုက်ကြည့်မည်
        response = requests.get(url, allow_redirects=True, timeout=10)
        
        # ၁။ လမ်းကြောင်းလွှဲခဲ့သည့် သမိုင်းကြောင်း (Redirect History) ကို စစ်ဆေးခြင်း
        print("=== (၁) လမ်းကြောင်းလွှဲမှု သမိုင်းကြောင်း (Redirect History) ===")
        if response.history:
            for i, hist in enumerate(response.history, 1):
                print(f"   [အဆင့် {i}] URL ဟောင်း: {hist.url}")
                print(f"            ➜ Status Code: {hist.status_code} (Redirect ဖြစ်သွားသည်)")
            print(f"👉 [နောက်ဆုံးရောက်ရှိသွားသော URL အစစ်]: {response.url}\n")
        else:
            print("   ➜ ဘယ် URL ဆီမှ လမ်းကြောင်းလွှဲခြင်းမရှိဘဲ မူရင်းအတိုင်း ပွင့်နေပါသည် ခင်ဗျာ။")
            print(f"   ➜ လက်ရှိ URL: {response.url}\n")

        # ၂။ Server Header အချက်အလက်များကို စစ်ဆေးခြင်း
        print("=== (၂) Server ရဲ့ နောက်ကွယ်က အချက်အလက်များ (HTTP Headers) ===")
        headers = response.headers
        
        # Web Server အမျိုးအစားကို ထုတ်ပြခြင်း
        server = headers.get('Server', 'ရှာမတွေ့ပါ')
        print(f"   ➜ Web Server အမျိုးအစား: {server}")
        
        # အသုံးပြုထားသော Framework သို့မဟုတ် နည်းပညာ (တချို့ site များတွင် ပိတ်ထားတတ်သည်)
        powered_by = headers.get('X-Powered-By', 'သီးသန့် ဖုံးကွယ်ထားပါသည်')
        print(f"   ➜ Powered By: {powered_by}")
        
        # Content Type ပြသခြင်း
        content_type = headers.get('Content-Type', 'ရှာမတွေ့ပါ')
        print(f"   ➜ Content Type: {content_type}\n")

    except requests.exceptions.RequestException as e:
        print(f"❌ ဝက်ဘ်ဆိုက်ကို လှမ်းချိတ်ဆက်ရာတွင် Error တက်သွားပါသည် - \n{e}")

if __name__ == "__main__":
    # စစ်ဆေးမည့် မူရင်း URL
    target_url = "https://result.dme.gov.mm"
    inspect_website(target_url)