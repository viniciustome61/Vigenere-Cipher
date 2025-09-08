import collections
import math

# Frequências das letras para o ataque de força bruta
# Fonte: https://pt.wikipedia.org/wiki/Frequ%C3%AAncia_de_letras
FREQ_PORTUGUES = [
    0.1463, 0.0104, 0.0388, 0.0499, 0.1257, 0.0102, 0.0130, 0.0128, 0.0618, 0.0040, 
    0.0002, 0.0278, 0.0474, 0.0505, 0.1073, 0.0252, 0.0120, 0.0653, 0.0781, 0.0434, 
    0.0463, 0.0167, 0.0001, 0.0021, 0.0001, 0.0047
]

FREQ_INGLES = [
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015, 0.06094, 0.06966, 0.00153, 
    0.00772, 0.04025, 0.02406, 0.06749, 0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 
    0.02758, 0.00978, 0.02360, 0.00150, 0.01974, 0.00074
]
# --- Funções de Cifra de Vigenère ---
def letra_para_numero(letra):
    return ord(letra.upper()) - ord('A')

def numero_para_letra(num):
    return chr((num % 26) + ord('A'))

def repetir_chave(texto, chave):
    return (chave * (len(texto) // len(chave) + 1))[:len(texto)]

def vigenere_cifrar(texto, chave):
    texto_limpo = ''.join(filter(str.isalpha, texto.upper()))
    chave = repetir_chave(texto_limpo, chave.upper())
    resultado = ""
    for t, k in zip(texto_limpo, chave):
        resultado += numero_para_letra(letra_para_numero(t) + letra_para_numero(k))
    return resultado

def vigenere_decifrar(cifrado, chave):
    cifrado_limpo = ''.join(filter(str.isalpha, cifrado.upper()))
    chave = repetir_chave(cifrado_limpo, chave.upper())
    resultado = ""
    for c, k in zip(cifrado_limpo, chave):
        resultado += numero_para_letra(letra_para_numero(c) - letra_para_numero(k))
    return resultado

# --- Funções para o Ataque ---

def encontrar_repeticoes(texto, tamanho_seq):
    """Encontra sequências repetidas e retorna suas posições."""
    sequencias = {}
    for i in range(len(texto) - tamanho_seq + 1):
        seq = texto[i:i+tamanho_seq]
        if seq in sequencias:
            sequencias[seq].append(i)
        else:
            sequencias[seq] = [i]
    return {k: v for k, v in sequencias.items() if len(v) > 1}

def calcular_distancias(posicoes):
    """Calcula as distâncias entre as posições de sequências repetidas."""
    distancias = []
    for pos_lista in posicoes.values():
        for i in range(len(pos_lista) - 1):
            distancias.append(pos_lista[i+1] - pos_lista[i])
    return distancias

def gcd(a, b):
    """Calcula o Máximo Divisor Comum (GCD) de dois números."""
    while b:
        a, b = b, a % b
    return a

def encontrar_fatores(numero):
    """Encontra todos os fatores de um número."""
    fatores = set()
    for i in range(2, int(math.sqrt(numero)) + 1):
        if numero % i == 0:
            fatores.add(i)
            fatores.add(numero//i)
    if numero > 1:
        fatores.add(numero)
    return list(fatores)

def estimar_tamanho_chave(cifrado, max_len=20):
    """Estima o tamanho da chave usando o Método Kasiski."""
    repeticoes = encontrar_repeticoes(cifrado, 3)
    distancias = calcular_distancias(repeticoes)
    
    if not distancias:
        print("Nenhuma sequência repetida encontrada. O texto pode ser muito curto.")
        return 0

    contagem_fatores = collections.Counter()
    for d in distancias:
        fatores = encontrar_fatores(d)
        contagem_fatores.update(fatores)

    # Ignora fatores menores que 2
    for i in range(2):
        if i in contagem_fatores:
            del contagem_fatores[i]

    # Encontra os tamanhos de chave mais prováveis
    provaveis = contagem_fatores.most_common(5)
    if not provaveis:
        print("Não foi possível estimar o tamanho da chave.")
        return 0
        
    print(f"Tamanhos de chave mais prováveis (Método Kasiski): {provaveis}")
    return provaveis[0][0] # Retorna o mais provável

def chi_quadrado(texto, freqs_esperadas):
    """Calcula o teste qui-quadrado para um texto contra as frequências esperadas."""
    contagem = collections.Counter(texto)
    total_letras = len(texto)
    estatistica = 0.0

    for i in range(26):
        letra = numero_para_letra(i)
        observado = contagem[letra]
        esperado = total_letras * freqs_esperadas[i]
        diferenca = observado - esperado
        estatistica += (diferenca * diferenca) / esperado if esperado > 0 else 0
    
    return estatistica

def encontrar_chave_ataque(cifrado, tamanho_chave, lingua):
    """Encontra a chave com base no tamanho e na análise de frequência."""
    if lingua == 'pt':
        freqs_lingua = FREQ_PORTUGUES
    elif lingua == 'en':
        freqs_lingua = FREQ_INGLES
    else:
        raise ValueError("Língua não suportada. Use 'pt' ou 'en'.")

    chave_encontrada = ""
    for i in range(tamanho_chave):
        coluna = cifrado[i::tamanho_chave]
        melhor_shift = -1
        min_chi = float('inf')

        for shift in range(26):
            # Tenta decifrar a coluna com a letra correspondente ao shift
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
            chave = input("Digite a chave: ").strip()
            cifrada = vigenere_cifrar(mensagem, chave)
            print("\nMensagem codificada:", cifrada)
        elif opcao == "2":
            mensagem = input("Digite a mensagem para decifrar: ").strip()
            chave = input("Digite a chave: ").strip()
            decifrada = vigenere_decifrar(mensagem, chave)
            print("\nMensagem decifrada:", decifrada)
        elif opcao == "3":
            cifrado = input("Cole a mensagem cifrada: ").strip().upper()
            cifrado = ''.join(filter(str.isalpha, cifrado))
            
            lingua = input("Qual a língua do texto original (pt/en)? ").strip().lower()
            if lingua not in ['pt', 'en']:
                print("Opção de língua inválida. Tente novamente.")
                continue

            print("\n--- Iniciando Ataque ---")
            # 1. Estimar tamanho da chave
            tamanho = estimar_tamanho_chave(cifrado)
            if tamanho == 0:
                continue
            
            print(f"\nUsando tamanho de chave estimado: {tamanho}")

            # 2. Encontrar a chave
            chave_recuperada = encontrar_chave_ataque(cifrado, tamanho, lingua)
            print(f"Chave recuperada: {chave_recuperada}")

            # 3. Decifrar o texto com a chave encontrada
            texto_original = vigenere_decifrar(cifrado, chave_recuperada)
            print(f"\nTexto original recuperado:\n{texto_original}")
            print("\n--- Fim do Ataque ---")
        elif opcao == '4':
            break
        else:
            print("Opção inválida!")