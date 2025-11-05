from fpdf import FPDF
from datetime import datetime
import sqlite3

class PDFRelatorioPesquisas(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'RELATORIO DETALHADO DE PESQUISAS', 0, 1, 'C')
        self.set_font('Arial', 'I', 12)
        self.cell(0, 10, 'Dados dos Paises Pesquisados', 0, 1, 'C')
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Pagina {self.page_no()}', 0, 0, 'C')
    
    def chapter_title(self, title):
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(2)
    
    def chapter_body(self, body):
        self.set_font('Arial', '', 11)
        # Remover caracteres especiais
        body = self.remover_caracteres_especiais(body)
        self.multi_cell(0, 6, body)
        self.ln()
    
    def remover_caracteres_especiais(self, texto):
        """Remove caracteres especiais que causam problemas no PDF"""
        # Substituir caracteres problemáticos
        substituicoes = {
            '€': 'EUR',
            '£': 'GBP',
            '¥': 'JPY',
            '₹': 'INR',
            '₽': 'RUB',
            '₩': 'KRW',
            '₺': 'TRY',
            '₴': 'UAH',
            '–': '-',
            '—': '-',
            '´': "'",
            '`': "'",
            'ª': 'a',
            'º': 'o',
            '°': ' graus',
            '±': '+/-',
            '×': 'x',
            '÷': '/',
            '¼': '1/4',
            '½': '1/2',
            '¾': '3/4',
            '¿': '?',
            '¡': '!',
            '§': 'S',
            '¶': 'P',
            '©': '(c)',
            '®': '(R)',
            '™': '(TM)',
            '†': '+',
            '‡': '++',
            '•': '-',
            '…': '...',
            '‰': '/1000',
            '‱': '/10000',
            '′': "'",
            '″': '"',
            '‴': "'''",
            '‵': '`',
            '‶': '"',
            '‷': "'''",
            '‸': '^',
            '‹': '<',
            '›': '>',
            '※': '*',
            '‼': '!!',
            '‽': '!?',
            '‾': '_',
            '⁀': '-',
            '⁁': '^',
            '⁂': '***',
            '⁃': '-',
            '⁄': '/',
            '⁅': '[',
            '⁆': ']',
            '⁇': '??',
            '⁈': '?!',
            '⁉': '!?',
            '⁊': '&',
            '⁋': ')',
            '⁌': '(',
            '⁍': ')',
            '⁎': '*',
            '⁏': ';',
            '⁐': '()',
            '⁑': '**',
            '⁒': '%',
            '⁓': '~',
            '⁔': '_',
            '⁕': '*',
            '⁖': '...',
            '⁗': '....',
            '⁘': '+',
            '⁙': '++',
            '⁚': ':',
            '⁛': ';',
            '⁜': '+',
            '⁝': '::',
            '⁞': ';;'
        }
        
        for char, substituicao in substituicoes.items():
            texto = texto.replace(char, substituicao)
        
        return texto

def obter_dados_paises():
    """Obtém todos os dados dos países do banco"""
    try:
        conn = sqlite3.connect('paises.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT nome_comum, nome_oficial, capital, continente, regiao, subregiao,
                   populacao, area, moeda_nome, moeda_simbolo, idioma_principal,
                   fuso_horario, url_bandeira, data_consulta
            FROM paises 
            ORDER BY data_consulta DESC
        ''')
        paises = cursor.fetchall()
        conn.close()
        return paises
    except sqlite3.Error as e:
        print(f"Erro ao acessar banco de dados: {e}")
        return []

def formatar_numero(numero):
    """Formata números com separadores de milhar"""
    try:
        return f"{int(numero):,}".replace(",", ".")
    except:
        return str(numero)

def limpar_moeda_simbolo(simbolo):
    """Remove caracteres especiais do símbolo da moeda"""
    if not simbolo:
        return "N/A"
    
    # Substituir símbolos problemáticos
    simbolo = simbolo.replace('€', 'EUR')
    simbolo = simbolo.replace('$', 'USD')
    simbolo = simbolo.replace('£', 'GBP')
    simbolo = simbolo.replace('¥', 'JPY')
    simbolo = simbolo.replace('₹', 'INR')
    
    return simbolo

def criar_relatorio_detalhado():
    # Criar instância do PDF
    pdf = PDFRelatorioPesquisas()
    
    # Obter dados do banco
    paises = obter_dados_paises()
    
    if not paises:
        print("Nenhum dado encontrado no banco. Execute primeiro o paises_api.py")
        return
    
    # CAPA
    pdf.add_page()
    pdf.set_font('Arial', 'B', 20)
    pdf.cell(0, 40, '', 0, 1, 'C')
    pdf.cell(0, 20, 'RELATORIO DE PESQUISAS', 0, 1, 'C')
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 20, 'Dados dos Paises Consultados', 0, 1, 'C')
    pdf.set_font('Arial', '', 14)
    pdf.cell(0, 10, f'Total de Paises: {len(paises)}', 0, 1, 'C')
    pdf.ln(20)
    pdf.set_font('Arial', 'I', 12)
    pdf.cell(0, 10, f'Data de geracao: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}', 0, 1, 'C')
    
    # RESUMO EXECUTIVO
    pdf.add_page()
    pdf.chapter_title('RESUMO EXECUTIVO')
    
    # Calcular estatísticas
    total_populacao = sum(pais[6] for pais in paises if pais[6])
    total_area = sum(pais[7] for pais in paises if pais[7])
    continentes = {}
    for pais in paises:
        continente = pais[3] if pais[3] and pais[3] != 'N/A' else 'Nao informado'
        continentes[continente] = continentes.get(continente, 0) + 1
    
    resumo = f"""
DADOS GERAIS DA PESQUISA:
- Total de paises pesquisados: {len(paises)}
- Populacao total: {formatar_numero(total_populacao)} habitantes
- Area total: {formatar_numero(total_area)} km2

DISTRIBUICAO POR CONTINENTE:
"""
    for continente, quantidade in continentes.items():
        resumo += f"- {continente}: {quantidade} pais(es)\n"
    
    resumo += f"""
PERIODO DA PESQUISA:
- Primeira consulta: {paises[-1][13] if paises else 'N/A'}
- Ultima consulta: {paises[0][13] if paises else 'N/A'}
- Relatorio gerado em: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
"""
    pdf.chapter_body(resumo)
    
    # DETALHES DE CADA PAÍS (apenas os 3 mais recentes)
    paises_recentes = paises[:3]  # Pega apenas os 3 mais recentes
    
    for i, pais in enumerate(paises_recentes, 1):
        pdf.add_page()
        
        # Título da página do país
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, f'PAIS: {pais[0]}', 0, 1, 'C')
        pdf.set_font('Arial', 'I', 12)
        pdf.cell(0, 10, f'Consulta realizada em: {pais[13]}', 0, 1, 'C')
        pdf.ln(5)
        
        # Informações básicas
        pdf.chapter_title('INFORMACOES BASICAS')
        info_basicas = f"""
Nome Oficial: {pais[1]}
Capital: {pais[2] if pais[2] and pais[2] != 'N/A' else 'Nao informada'}
Continente: {pais[3] if pais[3] and pais[3] != 'N/A' else 'Nao informado'}
Regiao: {pais[4]}
Sub-regiao: {pais[5]}
"""
        pdf.chapter_body(info_basicas)
        
        # Dados demográficos e geográficos
        pdf.chapter_title('DADOS DEMOGRAFICOS E GEOGRAFICOS')
        densidade = 'N/A'
        if pais[6] and pais[7] and pais[7] > 0:
            densidade = formatar_numero(round(pais[6] / pais[7]))
        
        dados_demo = f"""
Populacao: {formatar_numero(pais[6])} habitantes
Area: {formatar_numero(pais[7])} km2
Densidade demografica: {densidade} hab/km2
"""
        pdf.chapter_body(dados_demo)
        
        # Dados econômicos e culturais
        pdf.chapter_title('DADOS ECONOMICOS E CULTURAIS')
        moeda_simbolo_limpo = limpar_moeda_simbolo(pais[9])
        dados_econ = f"""
Moeda: {pais[8]} ({moeda_simbolo_limpo})
Idioma Principal: {pais[10]}
Fuso Horario: {pais[11]}
"""
        pdf.chapter_body(dados_econ)
        
        # Informações adicionais
        pdf.chapter_title('INFORMACOES ADICIONAIS')
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 6, f'URL da Bandeira: {pais[12]}', 0, 1)
        pdf.ln(2)
        
        # Adicionar uma linha separadora
        pdf.set_draw_color(200, 200, 200)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
    
    # COMPARAÇÃO ENTRE PAÍSES
    pdf.add_page()
    pdf.chapter_title('COMPARACAO ENTRE OS PAISES')
    
    # Tabela comparativa
    pdf.set_font('Arial', 'B', 10)
    col_widths = [40, 25, 25, 25, 25]
    
    # Cabeçalho da tabela
    headers = ['Pais', 'Populacao', 'Area (km2)', 'Densidade', 'Continente']
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, header, 1, 0, 'C')
    pdf.ln()
    
    # Dados da tabela (apenas os 3 mais recentes)
    pdf.set_font('Arial', '', 8)
    for pais in paises_recentes:
        nome = pais[0][:18] + '...' if len(pais[0]) > 18 else pais[0]
        populacao = formatar_numero(pais[6]) if pais[6] else 'N/A'
        area = formatar_numero(pais[7]) if pais[7] else 'N/A'
        densidade = formatar_numero(round(pais[6]/pais[7])) if pais[6] and pais[7] and pais[7] > 0 else 'N/A'
        continente = pais[3][:12] + '...' if pais[3] and len(pais[3]) > 12 else (pais[3] if pais[3] else 'N/A')
        
        pdf.cell(col_widths[0], 8, nome, 1)
        pdf.cell(col_widths[1], 8, populacao, 1, 0, 'R')
        pdf.cell(col_widths[2], 8, area, 1, 0, 'R')
        pdf.cell(col_widths[3], 8, densidade, 1, 0, 'R')
        pdf.cell(col_widths[4], 8, continente, 1, 0, 'C')
        pdf.ln()
    
    # ANÁLISES E ESTATÍSTICAS
    pdf.add_page()
    pdf.chapter_title('ANALISES E ESTATISTICAS DETALHADAS')
    
    if len(paises_recentes) > 1:
        # Encontrar maior e menor população
        paises_com_populacao = [p for p in paises_recentes if p[6]]
        if paises_com_populacao:
            maior_pop = max(paises_com_populacao, key=lambda x: x[6])
            menor_pop = min(paises_com_populacao, key=lambda x: x[6])
            
            # Encontrar maior e menor área
            paises_com_area = [p for p in paises_recentes if p[7]]
            maior_area = max(paises_com_area, key=lambda x: x[7])
            menor_area = min(paises_com_area, key=lambda x: x[7])
            
            analises = f"""
ANALISE COMPARATIVA:

POPULACAO:
- Pais mais populoso: {maior_pop[0]} ({formatar_numero(maior_pop[6])} hab)
- Pais menos populoso: {menor_pop[0]} ({formatar_numero(menor_pop[6])} hab)
- Diferenca: {formatar_numero(maior_pop[6] - menor_pop[6])} habitantes

AREA TERRITORIAL:
- Maior pais: {maior_area[0]} ({formatar_numero(maior_area[7])} km2)
- Menor pais: {menor_area[0]} ({formatar_numero(menor_area[7])} km2)
- Diferenca: {formatar_numero(maior_area[7] - menor_area[7])} km2

DISTRIBUICAO GEOGRAFICA:
"""
            for continente, quantidade in continentes.items():
                porcentagem = (quantidade / len(paises_recentes)) * 100
                analises += f"- {continente}: {quantidade} paises ({porcentagem:.1f}%)\n"
            
            pdf.chapter_body(analises)
    
    # Salvar PDF
    nome_arquivo = f'Relatorio_Pesquisas_Detalhado_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    pdf.output(nome_arquivo)
    
    print(f"Relatorio detalhado gerado com sucesso: {nome_arquivo}")
    print(f"Total de paises incluidos no relatorio: {len(paises_recentes)}")
    print("O arquivo foi salvo no mesmo diretorio do projeto")

if __name__ == "__main__":
    print("Gerando relatorio detalhado das pesquisas...")
    criar_relatorio_detalhado()