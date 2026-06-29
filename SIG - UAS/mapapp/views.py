from django.shortcuts import render
from .models import Provinsi
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json


@csrf_exempt
def ai_chat(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    body = json.loads(request.body)
    messages = body.get('messages', [])

    # Data per provinsi
    data_provinsi = {
        'Kalimantan Barat': {'sd': 4456, 'smp': 1392, 'sma': 477},
        'Kalimantan Tengah': {'sd': 2652, 'smp': 887, 'sma': 252},
        'Kalimantan Selatan': {'sd': 2932, 'smp': 646, 'sma': 212},
        'Kalimantan Timur': {'sd': 1955, 'smp': 719, 'sma': 240},
        'Kalimantan Utara': {'sd': 490, 'smp': 200, 'sma': 73},
    }

    # Hitung total di Python, jangan suruh AI menjumlahkan sendiri
    total_sd = sum(p['sd'] for p in data_provinsi.values())
    total_smp = sum(p['smp'] for p in data_provinsi.values())
    total_sma = sum(p['sma'] for p in data_provinsi.values())

    def fmt(n):
        return f"{n:,}".replace(",", ".")

    baris_provinsi = "\n".join(
        f"- {nama}: SD {fmt(p['sd'])}, SMP {fmt(p['smp'])}, SMA {fmt(p['sma'])}"
        for nama, p in data_provinsi.items()
    )

    system_prompt = f"""Kamu adalah asisten data yang membantu pengguna memahami data jumlah sekolah (SD, SMP, SMA negeri dan swasta) di 5 provinsi Kalimantan berdasarkan data BPS 2025.

Data per provinsi:
{baris_provinsi}

Total seluruh Kalimantan (sudah dihitung, jangan dihitung ulang):
- Total SD: {fmt(total_sd)}
- Total SMP: {fmt(total_smp)}
- Total SMA: {fmt(total_sma)}

Jika pengguna menanyakan total/jumlah keseluruhan, GUNAKAN angka total yang sudah disediakan di atas, jangan menjumlahkan sendiri secara manual karena rawan salah hitung.

Jawab dalam Bahasa Indonesia, singkat dan ramah. Jika ditanya di luar topik data sekolah Kalimantan, tolak dengan sopan dan arahkan ke topik tersebut."""

    full_messages = [{'role': 'system', 'content': system_prompt}] + messages

    response = requests.post(
        'https://api.groq.com/openai/v1/chat/completions',
        headers={
            'Authorization': f'Bearer {settings.GROQ_API_KEY}',
            'Content-Type': 'application/json',
        },
        json={
            'model': 'llama-3.1-8b-instant',
            'messages': full_messages,
            'max_tokens': 500,
        }
    )

    data = response.json()

    if 'choices' not in data:
        return JsonResponse({'reply': 'Error: ' + str(data.get('error', data))})

    reply = data['choices'][0]['message']['content']
    return JsonResponse({'reply': reply})


def index(request):
    selected = request.GET.get('jenjang', 'sd')
    provinsi_list = Provinsi.objects.all()
    return render(request, 'index.html', {
        'provinsi_list': provinsi_list,
        'selected': selected,
    })


def about(request):
    return render(request, 'about.html')