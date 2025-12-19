import sys

from simulacao import MotorDeSimulacao


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py ficheiro_parametros.json")
        return

    ficheiro = sys.argv[1]
    motor = MotorDeSimulacao.cria(ficheiro)
    motor.executa()


if __name__ == "__main__":
    main()