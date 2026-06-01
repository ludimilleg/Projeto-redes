import random

class Partida:
    def __init__(self):
        self.palavra = self.escolher_palavra()
        self.estado = ["_"] * len(self.palavra)
        self.erros = 0
        self.letras_usadas = []

    def escolher_palavra(self):
        with open("dados/palavras.txt", "r", encoding="utf-8") as arquivo:
            palavras = arquivo.read().splitlines()

        return random.choice(palavras).lower()

    def tentar_letra(self, letra):
        encontrou = False

        if letra in self.letras_usadas:
            print("nao pode repetir letra")
            return
        
        self.letras_usadas.append(letra)


        for i in range(len(self.palavra)):
            if self.palavra[i] == letra:
                self.estado[i] = letra
                encontrou = True
        
        if not encontrou:
            self.erros += 1

partida = Partida()

print(partida.palavra)

while "_" in partida.estado and partida.erros < 6:
    print("\n" + " ".join(partida.estado))
    print("erros :", partida.erros) #test
    letra = input("digite uma letra: ").lower() #test

    if len(letra) != 1:
        print("Apenas uma letra")
        continue

    partida.tentar_letra(letra)

if "_" not in partida.estado:
    print("venceu") #test
else:
    print("perdeu") #test
    print("palavra:", partida.palavra) #test

print("\n" + " ".join(partida.estado))