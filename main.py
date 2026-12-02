from src.experiences import main as experiences
from src.rendu import main as rendu
from src.verifications import main as verifications


def main():
    verifications()
    experiences()
    rendu()


if __name__ == "__main__":
    main()
