class Fallback:
    def __init__(self):
        self.FALLBACK = {
            'eu':'ia','você':'koe','nós':'iany','ele':'on','ela':'on','vocês':'vy','eles':'ony',
            'ser':'prot','estar':'prot','ter':'instan','ir':'tuvan','fazer':'drian',
            'sol':'lonion','lua':'vitra','água':'nitxina','fogo':'krosk','terra':'gaska','guerra':'kroskion','paz':'lani',
            'sim':'kul','não':'ne',
            'quem':'vinitxa','isso':'trosk',
            'espada':'pashar','orelha':'tinin','aviso':'pasharni',
            'comer':'brak','falar':'morsan','ver':'vorn','dar':'ron','pegar':'skav','dormir':'pidan','andar':'strev',
            'forte':'grol','leve':'levan','novo':'novi','velho':'star',
            'cidade':'kol','aldeia':'sels','ponte':'most','mapa':'karta',
            'livro':'litra','caneta':'skrip',
            'vida':'veta','morte':'smert','amor':'zhan','amigo':'frex','inimigo':'vrag',
            'fruto':'plod','rio':'ruxa','montanha':'vys',
            'porta':'dela','janela':'okno','tecido':'tela','osso':'kosta','árvore':'suk','sangue':'blad',
            'mundo':'mira','tempo':'vez','hora':'chas','dia':'daz','ano':'vik','número':'nomer',
            'um':'edna','dois':'dva','tres':'tri','quatro':'stor','cinco':'penta','seis':'sen','sete':'sev','oito':'okto','nove':'nova','dez':'decem',
            'chuva':'hrom','neve':'sneg','vento':'veter',
            'trabalhar':'tret','aprender':'skol','comprar':'bira','vender':'sala','medir':'mer',
            'cavalo':'drak','mula':'fen','abrir':'otk','fechar':'zak',
            'louvar':'hval','julgar':'krit','vazio':'pust','cheio':'ful'
        }

    def getFallback(self):
        return self.FALLBACK
