from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from transformers import AutoModelForQuestionAnswering, BertJapaneseTokenizer
import torch

# --- モデルは起動時に1回だけ読み込む（毎リクエストで読み込まない） ---
MODEL_NAME = "KoichiYasuoka/bert-base-japanese-wikipedia-ud-head"
tokenizer = BertJapaneseTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForQuestionAnswering.from_pretrained(MODEL_NAME)

# 固定コンテキスト（教材通り）
CONTEXT = "私の名前は山田です。趣味は動画鑑賞とショッピングです。年齢は30歳です。出身は大阪府です。仕事は医者です。"


def index(request):
    """ http://127.0.0.1:8000/chat/ """
    return render(request, "chat/index.html")


def reply(question: str) -> str:
    inputs = tokenizer.encode_plus(
        question,
        CONTEXT,
        add_special_tokens=True,
        return_tensors="pt",
    )
    input_ids = inputs["input_ids"].tolist()[0]

    with torch.no_grad():
        output = model(**inputs)

    answer_start = torch.argmax(output.start_logits)
    answer_end = torch.argmax(output.end_logits) + 1

    answer = tokenizer.convert_tokens_to_string(
        tokenizer.convert_ids_to_tokens(input_ids[answer_start:answer_end])
    )
    answer = answer.replace(" ", "").strip()

    # たまに空っぽになるので保険（教材から逸れない範囲の安全策）
    if not answer:
        answer = "うまく答えられませんでした。別の聞き方で質問してください。"
    return answer


@require_POST
def api_reply(request):
    """ JS(fetch)から呼ばれるAPI: JSONで返す """
    message = request.POST.get("message", "").strip()
    if not message:
        return JsonResponse({"error": "empty"}, status=400)

    bot_text = reply(message)
    return JsonResponse({"reply": bot_text})