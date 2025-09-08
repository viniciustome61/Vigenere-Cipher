import collections
import math

# --- Constantes e Frequências ---
FREQ_PORTUGUES = [
    0.1463, 0.0104, 0.0388, 0.0499, 0.1257, 0.0102, 0.0130, 0.0128, 0.0618, 0.0040, 
    0.0002, 0.0278, 0.0474, 0.0505, 0.1073, 0.0252, 0.0120, 0.0653, 0.0781, 0.0434, 
    0.0463, 0.0167, 0.0001, 0.0021, 0.0001, 0.0047
]
IC_PORTUGUES = 0.074

FREQ_INGLES = [
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015, 0.06094, 0.06966, 0.00153, 
    0.00772, 0.04025, 0.02406, 0.06749, 0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 
    0.02758, 0.00978, 0.02360, 0.00150, 0.01974, 0.00074
]
IC_INGLES = 0.067


# --- Funções Auxiliares da Cifra ---
def letra_para_numero(letra):
    return ord(letra.upper()) - ord('A')

def numero_para_letra(num):
    return chr((num % 26) + ord('A'))

def repetir_chave(texto, chave):
    return (chave * (len(texto) // len(chave) + 1))[:len(texto)]

# --- Funções de Cifrar e Decifrar ---
def vigenere_cifrar(texto, chave):
    chave_limpa = ''.join(filter(str.isalpha, chave.upper()))
    if not chave_limpa:
        print("Erro: A chave não pode estar vazia ou conter apenas caracteres não alfabéticos.")
        return ""
    
    texto_limpo = ''.join(filter(str.isalpha, texto.upper()))
    chave_repetida = repetir_chave(texto_limpo, chave_limpa)
    resultado = ""
    for t, k in zip(texto_limpo, chave_repetida):
        resultado += numero_para_letra(letra_para_numero(t) + letra_para_numero(k))
    return resultado

def vigenere_decifrar(cifrado, chave):
    chave_limpa = ''.join(filter(str.isalpha, chave.upper()))
    if not chave_limpa: return ""

    cifrado_limpo = ''.join(filter(str.isalpha, cifrado.upper()))
    chave_repetida = repetir_chave(cifrado_limpo, chave_limpa)
    resultado = ""
    for c, k in zip(cifrado_limpo, chave_repetida):
        resultado += numero_para_letra(letra_para_numero(c) - letra_para_numero(k))
    return resultado

# --- Funções para o Ataque ---

def calcular_ic(texto):
    """Calcula o Índice de Coincidência de um texto."""
    N = len(texto)
    if N <= 1: return 0.0
    
    counts = collections.Counter(texto)
    numerador = sum(n * (n - 1) for n in counts.values())
    denominador = N * (N - 1)
    
    return numerador / denominador if denominador > 0 else 0.0

def estimar_tamanho_chave_ic(cifrado, max_len=20):
    """Estima o tamanho da chave usando o método do Índice de Coincidência."""
    
    # Um texto aleatório tem IC ~0.038. Português tem IC ~0.074.
    # O limiar de 0.060 é um bom valor para separar o que é aleatório do que parece uma língua.
    LIMIAR_IC = 0.060
    
    candidatos = {}

    print("Testando possíveis tamanhos de chave (2 a 20) com Índice de Coincidência:")
    for tamanho_chave_teste in range(2, max_len + 1):
        ics_colunas = []
        for i in range(tamanho_chave_teste):
            coluna = cifrado[i::tamanho_chave_teste]
            ics_colunas.append(calcular_ic(coluna))
        
        ic_medio = sum(ics_colunas) / len(ics_colunas)
        candidatos[tamanho_chave_teste] = ic_medio
        print(f"  - Tamanho {tamanho_chave_teste}: IC médio = {ic_medio:.4f}")

    # Lógica de decisão:
    # Procura pelo PRIMEIRO tamanho de chave que ultrapassa o limiar.
    for tamanho, ic in candidatos.items():
        if ic > LIMIAR_IC:
            print(f"\nO tamanho {tamanho} (IC = {ic:.4f}) é o primeiro a ultrapassar o limiar de {LIMIAR_IC}.")
            return tamanho
            
    # Se, por algum motivo, nenhum passar do limiar, recorre ao maior IC (plano B)
    print("\nNenhum tamanho de chave ultrapassou o limiar. Recorrendo ao maior IC encontrado como plano B.")
    return max(candidatos, key=candidatos.get)

def chi_quadrado(texto, freqs_esperadas):
    contagem = collections.Counter(texto)
    total_letras = len(texto)
    if total_letras == 0: return float('inf')
    
    estatistica = 0.0
    for i in range(26):
        letra = numero_para_letra(i)
        observado = contagem[letra]
        esperado = total_letras * freqs_esperadas[i]
        diferenca = observado - esperado
        estatistica += (diferenca * diferenca) / esperado if esperado > 0 else 0
    
    return estatistica

def encontrar_chave_ataque(cifrado, tamanho_chave, lingua):
    if lingua == 'pt':
        freqs_lingua = FREQ_PORTUGUES
    elif lingua == 'en':
        freqs_lingua = FREQ_INGLES
    else:
        return "" # Retorna vazio se a lingua for invalida

    chave_encontrada = ""
    for i in range(tamanho_chave):
        coluna = cifrado[i::tamanho_chave]
        melhor_shift = -1
        min_chi = float('inf')

        for shift in range(26):
            texto_teste = ""
            letra_chave_teste = numero_para_letra(shift)
            for letra_coluna in coluna:
                texto_teste += numero_para_letra(letra_para_numero(letra_coluna) - letra_para_numero(letra_chave_teste))
            
            chi = chi_quadrado(texto_teste, freqs_lingua)
            if chi < min_chi:
                min_chi = chi
                melhor_shift = shift
        
        chave_encontrada += numero_para_letra(melhor_shift)
    
    return chave_encontrada

# --- Interface Principal ---
if __name__ == "__main__":
    while True:
        print("\nEscolha uma opção:")
        print("1 - Codificar mensagem")
        print("2 - Decifrar mensagem")
        print("3 - Atacar Cifra (Recuperar Senha)")
        print("4 - Sair")
        opcao = input("Digite 1, 2, 3 ou 4: ").strip()

        if opcao == "1":
            mensagem = input("Digite a mensagem para codificar: ").strip()
            chave = input("Digite a chave (apenas letras A-Z): ").strip()
            cifrada = vigenere_cifrar(mensagem, chave)
            if cifrada: print("\nMensagem codificada:", cifrada)
        elif opcao == "2":
            mensagem = input("Digite a mensagem para decifrar: ").strip()
            chave = input("Digite a chave (apenas letras A-Z): ").strip()
            decifrada = vigenere_decifrar(mensagem, chave)
            if decifrada: print("\nMensagem decifrada:", decifrada)
        elif opcao == "3":
            cifrado = input("Cole a mensagem cifrada: ").strip().upper()
            cifrado = ''.join(filter(str.isalpha, cifrado))
            
            lingua = input("Qual a língua do texto original (pt/en)? ").strip().lower()
            if lingua not in ['pt', 'en']:
                print("Língua inválida. Por favor, escolha 'pt' ou 'en'.")
                continue

            print("\n--- Iniciando Ataque ---")
            
            tamanho_chave = estimar_tamanho_chave_ic(cifrado)
            if tamanho_chave == 0:
                print("Não foi possível determinar o tamanho da chave.")
                continue
            
            print(f"\nTamanho de chave mais provável encontrado: {tamanho_chave}")

            chave_recuperada = encontrar_chave_ataque(cifrado, tamanho_chave, lingua)
            
            print("\n--- Fim do Ataque ---")
            print(f"Chave recuperada: {chave_recuperada}")
            texto_original = vigenere_decifrar(cifrado, chave_recuperada)
            print(f"Texto original recuperado:\n{texto_original}")

        elif opcao == '4':
            break
        else:
            print("Opção inválida!")