#!/usr/bin/env python3
"""
Script para consultar os modelos disponíveis da OpenAI
"""

from openai import OpenAI
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente
load_dotenv()

def list_openai_models():
    """Lista todos os modelos disponíveis da OpenAI"""
    try:
        # Inicializa o cliente OpenAI
        client = OpenAI()
        
        # Lista todos os modelos
        models = client.models.list()
        
        print("=== MODELOS DISPONÍVEIS DA OPENAI ===\n")
        
        # Filtra e organiza os modelos por tipo
        gpt_models = []
        other_models = []
        
        for model in models.data:
            if 'gpt' in model.id.lower():
                gpt_models.append(model.id)
            else:
                other_models.append(model.id)
        
        # Ordena os modelos
        gpt_models.sort()
        other_models.sort()
        
        print("🤖 MODELOS GPT:")
        for model in gpt_models:
            print(f"  - {model}")
        
        print(f"\n📊 OUTROS MODELOS ({len(other_models)} modelos):")
        for model in other_models[:10]:  # Mostra apenas os primeiros 10
            print(f"  - {model}")
        
        if len(other_models) > 10:
            print(f"  ... e mais {len(other_models) - 10} modelos")
        
        print(f"\n📈 TOTAL: {len(models.data)} modelos disponíveis")
        
        # Verifica modelos específicos que estamos usando
        current_models = ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo', 'gpt-3.5-turbo', 'gpt-4']
        print(f"\n✅ VERIFICAÇÃO DOS MODELOS ATUAIS:")
        for model in current_models:
            if model in gpt_models:
                print(f"  ✓ {model} - DISPONÍVEL")
            else:
                print(f"  ✗ {model} - NÃO ENCONTRADO")
        
    except Exception as e:
        print(f"❌ Erro ao consultar modelos da OpenAI: {e}")
        print("\nVerifique se:")
        print("1. A variável OPENAI_API_KEY está configurada")
        print("2. Você tem acesso à API da OpenAI")
        print("3. Sua chave de API é válida")

if __name__ == "__main__":
    list_openai_models()