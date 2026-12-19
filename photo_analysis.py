import os,json,base64,io
from PIL import Image

def analyze(raw):
    from image_upload import decode
    im=decode(raw); im.thumbnail((768,768))
    if not os.getenv('OPENAI_API_KEY'):
        # Central crop is only a rough color hint, not semantic recognition.
        w,h=im.size; r,g,b=im.crop((w//3,h//3,max(w//3+1,2*w//3),max(h//3+1,2*h//3))).resize((1,1)).getpixel((0,0))
        color='黑' if max(r,g,b)<75 else '白' if min(r,g,b)>220 else '灰' if max(r,g,b)-min(r,g,b)<25 else '米' if r>g>b and r>150 else '棕' if r>g>b else '藍' if b>r and b>g else '其他'
        return {'color':color},'未設定 AI 金鑰，僅提供粗略顏色提示；其他欄位請確認。'
    import requests
    buf=io.BytesIO();im.save(buf,format='JPEG')
    prompt='分析商品照片，回傳 JSON object: category (上衣/下身/洋裝/鞋子/外套), color (黑/白/灰/米/棕/藍/紅/粉/綠/紫/黃/其他), kind, material, low, high, tags (array), price (integer or null). 氣溫為估計，價格僅在照片明示時填寫，未知填 null。繁體中文。'
    res=requests.post('https://api.openai.com/v1/chat/completions',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},json={'model':os.getenv('REON_VISION_MODEL','gpt-4o-mini'),'response_format':{'type':'json_object'},'messages':[{'role':'user','content':[{'type':'text','text':prompt},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()}}]}]},timeout=45);res.raise_for_status()
    return json.loads(res.json()['choices'][0]['message']['content']),'AI 推估，請確認材質、氣溫與價格。'
