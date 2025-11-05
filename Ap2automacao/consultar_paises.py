import sqlite3

def consultar_todos_paises():
    """Consulta e exibe todos os dados dos países armazenados"""
    try:
        conn = sqlite3.connect('paises.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM paises ORDER BY nome_comum')
        paises = cursor.fetchall()
        
        print(f"\n{'='*80}")
        print(f"📊 CONSULTA COMPLETA - TODOS OS PAÍSES ARMAZENADOS")
        print(f"{'='*80}")
        
        if not paises:
            print("Nenhum país encontrado no banco de dados.")
        else:
            for pais in paises:
                print(f"\n{'─'*80}")
                print(f"🏛️  PAÍS: {pais[1]} (ID: {pais[0]})")
                print(f"{'─'*80}")
                print(f"📋 Nome Oficial: {pais[2]}")
                print(f"📍 Capital: {pais[3]}")
                print(f"🌍 Continente: {pais[4]}")
                print(f"🗺️  Região: {pais[5]}")
                print(f"📍 Sub-região: {pais[6]}")
                print(f"👥 População: {pais[7]:,} habitantes")
                print(f"📏 Área: {pais[8]:,.2f} km²")
                print(f"💰 Moeda: {pais[9]} ({pais[10]})")
                print(f"🗣️  Idioma Principal: {pais[11]}")
                print(f"⏰ Fuso Horário: {pais[12]}")
                print(f"🎌 URL da Bandeira: {pais[13]}")
                print(f"📅 Data da Consulta: {pais[14]}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao acessar o banco de dados: {e}")
        print("💡 Certifique-se de que o arquivo 'paises.db' existe no mesmo diretório.")

def estatisticas_banco():
    """Exibe estatísticas do banco de dados"""
    try:
        conn = sqlite3.connect('paises.db')
        cursor = conn.cursor()
        
        # Total de países
        cursor.execute('SELECT COUNT(*) FROM paises')
        total = cursor.fetchone()[0]
        
        # Continentes
        cursor.execute('SELECT continente, COUNT(*) FROM paises GROUP BY continente')
        continentes = cursor.fetchall()
        
        # População total
        cursor.execute('SELECT SUM(populacao) FROM paises')
        pop_total_result = cursor.fetchone()[0]
        pop_total = pop_total_result if pop_total_result else 0
        
        # Área total
        cursor.execute('SELECT SUM(area) FROM paises')
        area_total_result = cursor.fetchone()[0]
        area_total = area_total_result if area_total_result else 0
        
        print(f"\n{'='*50}")
        print(f"📈 ESTATÍSTICAS DO BANCO DE DADOS")
        print(f"{'='*50}")
        print(f"📊 Total de países armazenados: {total}")
        print(f"👥 População total: {pop_total:,} habitantes")
        print(f"📏 Área total: {area_total:,.2f} km²")
        
        if continentes:
            print(f"\n🌍 Distribuição por continente:")
            for continente, count in continentes:
                print(f"   • {continente}: {count} país(es)")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao calcular estatísticas: {e}")

if __name__ == "__main__":
    consultar_todos_paises()
    estatisticas_banco()