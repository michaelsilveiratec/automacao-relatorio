import sqlite3
import requests
import json
from datetime import datetime

def criar_banco_dados():
    """Cria o banco de dados e a tabela paises"""
    try:
        conn = sqlite3.connect('paises.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS paises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_comum TEXT NOT NULL,
                nome_oficial TEXT NOT NULL,
                capital TEXT,
                continente TEXT,
                regiao TEXT,
                subregiao TEXT,
                populacao INTEGER,
                area REAL,
                moeda_nome TEXT,
                moeda_simbolo TEXT,
                idioma_principal TEXT,
                fuso_horario TEXT,
                url_bandeira TEXT,
                data_consulta TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ Banco de dados 'paises.db' e tabela 'paises' criados com sucesso!")
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao criar banco de dados: {e}")

def buscar_dados_pais(nome_pais):
    """Busca dados de um país na API REST"""
    url = f"https://restcountries.com/v3.1/name/{nome_pais}?fullText=true"
    
    try:
        print(f"🔍 Fazendo requisição para: {url}")
        response = requests.get(url, timeout=10)
        
        # Se não encontrar com fullText, tenta busca normal
        if response.status_code == 404:
            url = f"https://restcountries.com/v3.1/name/{nome_pais}"
            print(f"🔍 Tentando busca normal: {url}")
            response = requests.get(url, timeout=10)
        
        response.raise_for_status()
        
        dados = response.json()
        
        # Verificar se encontrou o país
        if not dados:
            print(f"❌ País '{nome_pais}' não encontrado!")
            return None
        
        # A API retorna um array, pegamos o primeiro resultado
        pais = dados[0]
        
        # Extrair informações
        nome_comum = pais.get('name', {}).get('common', 'N/A')
        nome_oficial = pais.get('name', {}).get('official', 'N/A')
        
        # Capital (pode ser uma lista)
        capital = 'N/A'
        if pais.get('capital'):
            capital = pais['capital'][0]
        
        # CORREÇÃO: Buscar continente corretamente
        continente = pais.get('continents', ['N/A'])[0] if pais.get('continents') else 'N/A'
        
        regiao = pais.get('region', 'N/A')
        subregiao = pais.get('subregion', 'N/A')
        populacao = pais.get('population', 0)
        area = pais.get('area', 0)
        
        # Extrair moeda
        moedas = pais.get('currencies', {})
        moeda_nome = 'N/A'
        moeda_simbolo = 'N/A'
        if moedas:
            primeira_moeda = list(moedas.keys())[0]
            moeda_info = moedas[primeira_moeda]
            moeda_nome = moeda_info.get('name', 'N/A')
            moeda_simbolo = moeda_info.get('symbol', 'N/A')
        
        # Extrair idioma
        idiomas = pais.get('languages', {})
        idioma_principal = 'N/A'
        if idiomas:
            idioma_principal = list(idiomas.values())[0]
        
        # Extrair fuso horário
        fusos = pais.get('timezones', [])
        fuso_horario = fusos[0] if fusos else 'N/A'
        
        # URL da bandeira
        url_bandeira = pais.get('flags', {}).get('png', 'N/A')
        
        print(f"✅ Dados encontrados para: {nome_comum}")
        print(f"📍 Continente: {continente}")  # Debug
        
        return {
            'nome_comum': nome_comum,
            'nome_oficial': nome_oficial,
            'capital': capital,
            'continente': continente,
            'regiao': regiao,
            'subregiao': subregiao,
            'populacao': populacao,
            'area': area,
            'moeda_nome': moeda_nome,
            'moeda_simbolo': moeda_simbolo,
            'idioma_principal': idioma_principal,
            'fuso_horario': fuso_horario,
            'url_bandeira': url_bandeira
        }
        
    except requests.exceptions.HTTPError as e:
        print(f"❌ Erro HTTP ao buscar '{nome_pais}': {e}")
        return None
    except requests.exceptions.ConnectionError:
        print(f"❌ Erro de conexão. Verifique sua internet.")
        return None
    except requests.exceptions.Timeout:
        print(f"❌ Timeout na requisição para '{nome_pais}'")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro na requisição para '{nome_pais}': {e}")
        return None
    except Exception as e:
        print(f"❌ Erro inesperado ao buscar '{nome_pais}': {e}")
        return None

def inserir_dados_pais(dados_pais):
    """Insere os dados do país no banco de dados"""
    try:
        conn = sqlite3.connect('paises.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO paises (
                nome_comum, nome_oficial, capital, continente, regiao, subregiao,
                populacao, area, moeda_nome, moeda_simbolo, idioma_principal,
                fuso_horario, url_bandeira
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            dados_pais['nome_comum'],
            dados_pais['nome_oficial'],
            dados_pais['capital'],
            dados_pais['continente'],
            dados_pais['regiao'],
            dados_pais['subregiao'],
            dados_pais['populacao'],
            dados_pais['area'],
            dados_pais['moeda_nome'],
            dados_pais['moeda_simbolo'],
            dados_pais['idioma_principal'],
            dados_pais['fuso_horario'],
            dados_pais['url_bandeira']
        ))
        
        conn.commit()
        conn.close()
        print(f"✅ Dados de '{dados_pais['nome_comum']}' inseridos no banco de dados!")
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao inserir dados no banco: {e}")

def exibir_dados_pais(dados_pais):
    """Exibe os dados do país de forma organizada"""
    print(f"\n{'='*60}")
    print(f"📋 DADOS DO PAÍS: {dados_pais['nome_comum']}")
    print(f"{'='*60}")
    print(f"🏛️  Nome Oficial: {dados_pais['nome_oficial']}")
    print(f"📍 Capital: {dados_pais['capital']}")
    print(f"🌍 Continente: {dados_pais['continente']}")
    print(f"🗺️  Região: {dados_pais['regiao']}")
    print(f"📍 Sub-região: {dados_pais['subregiao']}")
    print(f"👥 População: {dados_pais['populacao']:,} habitantes")
    print(f"📏 Área: {dados_pais['area']:,.2f} km²")
    print(f"💰 Moeda: {dados_pais['moeda_nome']} ({dados_pais['moeda_simbolo']})")
    print(f"🗣️  Idioma Principal: {dados_pais['idioma_principal']}")
    print(f"⏰ Fuso Horário: {dados_pais['fuso_horario']}")
    print(f"🎌 URL da Bandeira: {dados_pais['url_bandeira']}")

def consultar_paises_banco():
    """Consulta e exibe todos os países armazenados no banco"""
    try:
        conn = sqlite3.connect('paises.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM paises ORDER BY data_consulta DESC')
        paises = cursor.fetchall()
        
        print(f"\n{'='*60}")
        print(f"📊 PAÍSES ARMAZENADOS NO BANCO DE DADOS")
        print(f"{'='*60}")
        
        if not paises:
            print("Nenhum país encontrado no banco de dados.")
        else:
            for pais in paises:
                print(f"\n📌 {pais[1]} (ID: {pais[0]})")
                print(f"   🏛️  Oficial: {pais[2]}")
                print(f"   📍 Capital: {pais[3]}")
                print(f"   🌍 Continente: {pais[4]}")
                print(f"   👥 População: {pais[7]:,}")
                print(f"   📅 Data da consulta: {pais[14]}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao consultar banco de dados: {e}")

def main():
    """Função principal do programa"""
    print("🌎 SISTEMA DE CONSULTA DE PAÍSES")
    print("=" * 50)
    
    # Criar banco de dados
    criar_banco_dados()
    
    # Solicitar nomes dos países
    paises = []
    print("\nDigite o nome de 3 países para consulta:")
    
    for i in range(3):
        while True:
            nome_pais = input(f"\n📝 Digite o nome do {i+1}º país: ").strip()
            if nome_pais:
                paises.append(nome_pais)
                break
            else:
                print("❌ Por favor, digite um nome válido.")
    
    # Buscar e armazenar dados
    paises_encontrados = 0
    
    for nome_pais in paises:
        print(f"\n{'─'*50}")
        print(f"🔍 Buscando dados para: {nome_pais}")
        
        dados_pais = buscar_dados_pais(nome_pais)
        
        if dados_pais:
            exibir_dados_pais(dados_pais)
            inserir_dados_pais(dados_pais)
            paises_encontrados += 1
        else:
            print(f"❌ Não foi possível obter dados para '{nome_pais}'")
            print("💡 Dica: Verifique a ortografia ou tente o nome em inglês.")
    
    # Exibir dados armazenados
    if paises_encontrados > 0:
        consultar_paises_banco()
        print(f"\n🎉 Programa finalizado! {paises_encontrados} país(es) foram armazenados em 'paises.db'")
    else:
        print(f"\n⚠️  Nenhum país foi encontrado. Verifique os nomes e tente novamente.")

if __name__ == "__main__":
    main()