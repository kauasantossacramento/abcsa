"""Popula o banco com o conteúdo extraído de abcsa.org.br (ver docs/ABCSA.md).

Uso:
    python manage.py seed_abcsa            # cria o que não existir
    python manage.py seed_abcsa --reset    # apaga e recria todo o conteúdo
"""
import json
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from apps.core.models import (Address, BoardMember, HighlightCard, HomePage, Institutional,
                              Location, MenuItem, Page, PageBlock, SiteSettings, Stat, Value)
from apps.news.models import Category, Post
from apps.presentation.models import Presentation, Slide
from apps.projects.models import Project, ProjectImage, ProjectItem, System
from apps.transparency.models import (Document, DocumentGroup, Municipality, Notice,
                                      TransparencyPage)

BASE = Path(settings.BASE_DIR)
PHOTOS = BASE / "static" / "img" / "photos"
SEED = BASE / "apps" / "core" / "seed"


def photo(field, name):
    """Anexa uma foto do acervo (static/img/photos) a um ImageField."""
    path = PHOTOS / f"{name}.jpg"
    with path.open("rb") as fh:
        field.save(path.name, File(fh), save=False)


class Command(BaseCommand):
    help = "Popula o site com o conteúdo institucional da ABCSA."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Apaga o conteúdo antes de recriar")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["reset"]:
            for model in (Slide, Presentation, Notice, Municipality, Document, DocumentGroup,
                          TransparencyPage, Post, Category, ProjectImage, ProjectItem, Project,
                          System, PageBlock, Page, Location, BoardMember, Value, Institutional,
                          Stat, HighlightCard, HomePage, MenuItem, Address, SiteSettings):
                model.objects.all().delete()
        self.settings()
        self.menu()
        self.home()
        self.institutional()
        self.projects()
        self.locations()
        self.news()
        self.transparency()
        self.pages()
        self.presentation()
        self.stdout.write(self.style.SUCCESS("Conteúdo da ABCSA carregado."))

    # ------------------------------------------------------------------
    def settings(self):
        s = SiteSettings.load()
        s.name = "Associação Brasileira de Consciência Socioambiental"
        s.acronym = "ABCSA"
        s.tagline = "Educação que transforma comunidades"
        s.seo_description = (
            "A ABCSA é uma organização social sem fins lucrativos que promove educação "
            "transformadora, saúde, gestão e cultura em parceria com o poder público.")
        s.phone = "(82) 99167-0148"
        s.phone_secondary = "(82) 98749-8055"
        s.whatsapp = "5582991670148"
        s.email = "contato@abcsa.org.br"
        s.instagram_url = "https://www.instagram.com/abcsa.brasil"
        s.instagram_handle = "@abcsa.brasil"
        s.hours = "Segunda a sexta · 08h30 às 17h"
        s.ged_url = "https://aldeciaraujo.e-clic.net/Account/Login"
        s.footer_about = (
            "Organização social sem fins lucrativos que atua com segurança, confiabilidade e "
            "transparência para fomentar o progresso da sociedade por meio da educação.")
        s.newsletter_title = "Assine nossa newsletter"
        s.newsletter_text = "Receba novidades sobre projetos, capacitações e editais."
        s.copyright = "© ABCSA · Todos os direitos reservados."
        s.save()
        if not s.addresses.exists():
            for i, (label, street, city, uf, cep) in enumerate([
                ("Belo Horizonte · MG", "Rua Rio Grande do Norte, 1560, Sala 608 · Savassi",
                 "Belo Horizonte", "MG", ""),
                ("Maceió · AL", "Avenida Mendonça Júnior, 83, Sala 105 · Gruta de Lourdes",
                 "Maceió", "AL", "57052-480"),
                ("São Gonçalo dos Campos · BA",
                 "R. Campos Sales, 16, Loja 21, Vila Elza Open Mall 2 · Centro",
                 "São Gonçalo dos Campos", "BA", "44330-000"),
            ]):
                Address.objects.create(settings=s, label=label, street=street, city=city, uf=uf,
                                       cep=cep, order=i)

    def menu(self):
        if MenuItem.objects.exists():
            return
        items = [
            ("Início", "/", []),
            ("Institucional", "/institucional/", [
                ("Quem somos", "/institucional/", "Missão, visão e valores", "apartment"),
                ("Governança", "/governanca/", "Diretoria e conselhos", "groups"),
            ]),
            ("Projetos", "/projetos/", [
                ("Mais Ação", "/projetos/mais-acao/", "Educação e tecnologia", "school"),
                ("Mais Saúde", "/projetos/mais-saude/", "Gestão humanizada da saúde", "favorite"),
                ("Mais Gestão", "/projetos/mais-gestao/", "Eficiência na gestão pública", "monitoring"),
                ("Mais Cultura", "/projetos/mais-cultura/", "Arte como transformação", "theater_comedy"),
            ]),
            ("Sistemas", "/sistemas/", [
                ("ABCSA EDUCA", "https://educa.abcsa.org.br/", "Universidade corporativa", "cast_for_education"),
                ("ABCSA CAD", "https://cad.abcsa.org.br/", "Cadastro e acompanhamento", "badge"),
                ("ABCSA PESQ", "https://pesq.abcsa.org.br/", "Pesquisas educacionais", "query_stats"),
            ]),
            ("Transparência", "/transparencia/", [
                ("Visão geral", "/transparencia/", "LGPD, compliance e documentos", "visibility"),
                ("Documentação", "/transparencia/documentacao/", "Estatuto, certidões e termos", "folder_open"),
                ("Editais e avisos", "/transparencia/editais/", "Por município", "gavel"),
            ]),
            ("Notícias", "/noticias/", []),
            ("Contato", "/contato/", []),
        ]
        for i, (label, url, children) in enumerate(items):
            parent = MenuItem.objects.create(label=label, url=url, order=i)
            for j, (cl, cu, cd, ci) in enumerate(children):
                MenuItem.objects.create(parent=parent, label=cl, url=cu, description=cd, icon=ci,
                                        order=j, new_tab=cu.startswith("http"))

    def home(self):
        h = HomePage.load()
        h.hero_kicker = "Organização social sem fins lucrativos"
        h.hero_title = "Educação que transforma comunidades em todo o Brasil"
        h.hero_highlight = "transforma comunidades"
        h.hero_text = (
            "Desenvolvemos soluções em educação, saúde, gestão e cultura em parceria com o poder "
            "público — com segurança, confiabilidade e transparência.")
        h.hero_cta_label = "Conheça o Mais Ação"
        h.hero_cta_url = "/projetos/mais-acao/"
        h.hero_cta2_label = "Assista à apresentação"
        h.hero_cta2_url = "/apresentacao/"
        h.about_kicker = "Quem somos"
        h.about_title = "Parcerias sólidas para serviços públicos de excelência"
        h.about_text = (
            "A **ABCSA** é uma organização social sem fins lucrativos, devidamente registrada "
            "conforme a legislação brasileira, que atua com base em valores de **segurança, "
            "confiabilidade e transparência**.\n\n"
            "Desenvolvemos continuamente ferramentas e soluções que atendem às demandas de nossos "
            "parceiros, com o cerne voltado à **Educação** e atuação em saúde, infraestrutura, "
            "tecnologia e cultura — para fomentar o progresso da sociedade.")
        h.projects_kicker = "Áreas de atuação"
        h.projects_title = "Quatro frentes, um mesmo propósito"
        h.projects_text = ("Nossos projetos “Mais” levam tecnologia, formação e gestão a quem mais "
                           "precisa, sempre com foco em inclusão, equidade e inovação.")
        h.stats_kicker = "O Mais Ação em números"
        h.stats_title = "Impacto real, medido em pessoas"
        h.stats_text = ("Atividades desenvolvidas em seis áreas temáticas, com corpo técnico "
                        "qualificado e larga experiência de mercado.")
        h.educa_kicker = "ABCSA EDUCA"
        h.educa_title = "Uma nova jornada de aprendizado e crescimento"
        h.educa_text = (
            "Nossa **Universidade Corporativa** é dedicada ao desenvolvimento pessoal e "
            "profissional. São cursos rápidos, **gratuitos e com certificado**, ministrados por "
            "professores qualificados e experientes em diversas áreas.")
        h.educa_cta_label = "Acessar a plataforma"
        h.educa_cta_url = "https://educa.abcsa.org.br/"
        h.presence_kicker = "Presença territorial"
        h.presence_title = "Do sertão alagoano ao recôncavo baiano"
        h.presence_text = ("Atuamos em parceria com prefeituras e secretarias por meio de Termos de "
                           "Fomento e de Colaboração, com escritórios em MG, AL e BA.")
        h.news_kicker = "Fique por dentro"
        h.news_title = "Últimas notícias"
        h.cta_title = "Leve o Projeto Mais Ação para a sua cidade"
        h.cta_text = ("Tecnologia, formação de professores e acompanhamento pedagógico em um único "
                      "projeto, alinhado à BNCC Computação.")
        h.cta_label = "Fale com a nossa equipe"
        h.cta_url = "/contato/"
        h.contact_kicker = "Fale conosco"
        h.contact_title = "Vamos construir juntos"
        h.contact_text = "Envie sua mensagem — nossa equipe retornará o mais breve possível."
        if not h.hero_image:
            photo(h.hero_image, "hero-classroom")
            photo(h.about_image, "students-laptops")
            photo(h.about_image_2, "kids-smiling")
            photo(h.educa_image, "tech-students")
        h.save()
        if not h.cards.exists():
            for i, (t, x, ic, u) in enumerate([
                ("Institucional", "Somos uma organização social sem fins lucrativos.", "apartment",
                 "/institucional/"),
                ("Mais Ação", "O projeto que está revolucionando a educação.", "rocket_launch",
                 "/projetos/mais-acao/"),
                ("GED", "Acesso ao Sistema de Gestão Eletrônica de Documentos.", "folder_managed",
                 "https://aldeciaraujo.e-clic.net/Account/Login"),
            ]):
                HighlightCard.objects.create(home=h, title=t, text=x, icon=ic, url=u, order=i)
        if not Stat.objects.exists():
            for i, (label, value, prefix, icon, desc) in enumerate([
                ("Cidades atendidas", 5, "", "location_city", "Municípios com o Mais Ação em execução"),
                ("Cursos ofertados", 90, "", "school", "Capacitações para alunos, professores e gestores"),
                ("Chromebooks distribuídos", 2500, "", "laptop_chromebook", "Equipamentos entregues às redes municipais"),
                ("Alunos impactados", 3540, "+", "diversity_3", "Estudantes alcançados diretamente"),
            ]):
                Stat.objects.create(label=label, value=value, prefix=prefix, icon=icon,
                                    description=desc, order=i)

    def institutional(self):
        p = Institutional.load()
        p.hero_kicker = "Institucional"
        p.hero_title = "Educação como alicerce de uma sociedade mais justa"
        p.hero_text = ("Conheça quem somos, no que acreditamos e como trabalhamos para fomentar o "
                       "progresso da sociedade.")
        p.about_title = "Quem somos"
        p.about_text = (
            "A ABCSA é uma organização social sem fins lucrativos, devidamente registrada conforme "
            "a legislação brasileira, que atua com base em valores de **segurança, confiabilidade "
            "e transparência**.\n\n"
            "Seu compromisso está relacionado com o estabelecimento de **parcerias sólidas**, a fim "
            "de priorizar a execução de uma assistência com excelência na qualidade dos serviços "
            "prestados pela administração pública.\n\n"
            "A instituição empenha-se continuamente em desenvolver ferramentas e soluções que "
            "melhor atendam às demandas de nossos parceiros, com o cerne voltado à área da "
            "**Educação**, bem como outras áreas técnicas relevantes tais como saúde, "
            "infraestrutura, tecnologia e cultura, cujo intuito maior é fomentar o progresso da "
            "sociedade.")
        p.mission = (
            "Promover uma **educação transformadora e de alta qualidade**, tornando-a acessível à "
            "comunidade. Capacitar indivíduos e fortalecê-los para que possam explorar ao máximo "
            "seus direitos e potencialidades — com foco em inclusão, equidade e inovação.")
        p.vision = (
            "Um futuro no qual a educação constitua o **alicerce de uma sociedade mais justa, "
            "equitativa e próspera**, sendo referência na promoção de práticas educacionais que "
            "produzam impactos positivos e duradouros.")
        p.values_title = "Nossos valores"
        p.values_text = "Princípios que orientam cada projeto, parceria e decisão."
        p.quote = ("A educação é um direito garantido para todos e um instrumento de "
                   "transformação social.")
        p.governance_title = "Governança"
        p.governance_text = (
            "Somos uma organização social sem fins lucrativos, devidamente registrada de acordo "
            "com a legislação vigente no Brasil, com estrutura de **Diretoria, Conselho de "
            "Administração e Conselho Fiscal**.")
        p.ethics_text = (
            "Temos a **ética** como um de nossos principais valores, pois atuamos em parceria com "
            "instituições públicas e privadas. Por isso, esperamos que todos os nossos "
            "colaboradores pratiquem, disseminem e defendam a ética em todas as relações.")
        if not p.hero_image:
            photo(p.hero_image, "conference")
            photo(p.about_image, "classroom-teacher")
            photo(p.purpose_image, "hands-plant")
            photo(p.governance_image, "auditorium")
        p.save()
        if not p.values.exists():
            values = [
                ("Inclusão", "diversity_1", "Educação que respeita a diversidade e promove equidade.",
                 "A ABCSA compromete-se a oferecer uma educação que satisfaça integralmente as "
                 "necessidades de todos os indivíduos, assegurando o respeito pela diversidade e "
                 "promovendo a equidade de oportunidades."),
                ("Excelência", "workspace_premium", "Qualidade e relevância em cada projeto.",
                 "Elevados padrões de desempenho: cada projeto e ação são submetidos a um processo "
                 "minucioso de avaliação e aprimoramento, com resultados que superam expectativas."),
                ("Inovação", "lightbulb", "Criatividade para práticas educacionais de impacto.",
                 "Abordagens criativas e inovadoras são fundamentais para métodos de ensino que "
                 "respondam às necessidades dos alunos e gerem impacto duradouro."),
                ("Ética", "verified_user", "Transparência, integridade e responsabilidade.",
                 "Atuamos com total transparência, garantindo que todas as práticas e decisões "
                 "sejam conduzidas de maneira ética, inspirando confiança e credibilidade."),
                ("Compromisso social", "volunteer_activism", "Educação como veículo de transformação.",
                 "Contribuímos para o bem-estar social e o desenvolvimento sustentável das "
                 "comunidades, fortalecendo as condições de vida das populações assistidas."),
            ]
            for i, (n, ic, s, d) in enumerate(values):
                Value.objects.create(page=p, name=n, icon=ic, summary=s, description=d, order=i)
        if not BoardMember.objects.exists():
            members = [
                ("Alan Ribeiro", "Presidente", "diretoria",
                 "http://buscatextual.cnpq.br/buscatextual/visualizacv.do?metodo=apresentar&id=K4256011A6"),
                ("Josevan Souza dos Santos", "Diretor Administrativo", "diretoria", ""),
                ("Caroline Denise Tanan Queiroz Sales", "Presidente do Conselho de Administração", "administracao", ""),
                ("Cintia Varandas Ladeira", "Conselheira Administrativa", "administracao", ""),
                ("Joice Carvalho Teles", "Conselheira Administrativa", "administracao", ""),
                ("Ítalo Silva Dórea", "Conselheiro Administrativo", "administracao", ""),
                ("Luana Mercia dos Santos Bispo", "Conselheira Administrativa", "administracao", ""),
                ("Érica Soraia Maria Araújo", "Conselheira Administrativa", "administracao", ""),
                ("Ivan de Melo Nogueira", "Presidente do Conselho Fiscal", "fiscal", ""),
                ("Letícia Santana de Oliveira", "Conselheira Fiscal", "fiscal", ""),
                ("Rafael Almeida Lemos", "Conselheiro Fiscal", "fiscal", ""),
            ]
            for i, (n, r, g, link) in enumerate(members):
                BoardMember.objects.create(name=n, role=r, group=g, link=link, order=i)

    def projects(self):
        if Project.objects.exists():
            return
        acao = Project.objects.create(
            name="Mais Ação", slug="mais-acao", area="educacao", icon="school", color="#53B04B",
            is_featured=True, order=0,
            tagline="O projeto que está revolucionando a educação",
            summary=("Tecnologia, formação e inovação pedagógica para redes municipais de ensino, "
                     "em parceria com o Google for Education."),
            body=(
                "O **Projeto Mais Ação**, uma iniciativa pioneira e inovadora da ABCSA, tem como "
                "aspiração transformar a educação em comunidades. O projeto cria um ambiente "
                "educacional que **transcende os limites da sala de aula**, com enfoque na "
                "inclusão, colaboração e excelência acadêmica, preparando os jovens para os "
                "desafios do século XXI.\n\n"
                "Seu compromisso com o desenvolvimento pessoal e social dos estudantes incentiva a "
                "autoexpressão, a criatividade e a resolução de problemas. Além do currículo "
                "tradicional, há atividades extracurriculares, projetos de serviço comunitário e "
                "iniciativas de liderança.\n\n"
                "Em parceria com instituições educacionais e Prefeituras, são ofertados cursos "
                "especializados para professores e gestores. Com o **Google for Education**, o "
                "projeto facilita a criação de salas virtuais Google, promovendo aprendizado "
                "colaborativo e acesso a recursos educacionais de qualidade."),
            objective_title="Como o Mais Ação chega às escolas",
            objective=(
                "- Implantação e manutenção de infraestrutura tecnológica nas unidades escolares\n"
                "- Disponibilização de Chromebooks, tablets e ambientes virtuais de aprendizagem\n"
                "- Formação continuada e mentoria pedagógica\n"
                "- Suporte técnico e avaliação de competências digitais e de aprendizagem\n"
                "- Alinhamento à **BNCC Computação**"),
            impact=("Uma educação que forma cidadãos com sólida formação intelectual, profunda "
                    "consciência cívica e apurada sensibilidade humana, capazes de contribuir para "
                    "uma sociedade mais justa, equânime e próspera."),
        )
        photo(acao.cover_image, "hero-classroom")
        photo(acao.card_image, "tech-students")
        acao.save()
        programs = [
            ("CTG", "Capacitações em Tecnologias Google", "devices",
             "Formação intensiva para estudantes e docentes da rede municipal no ecossistema "
             "**Google Workspace for Education** — Drive, Documentos, Planilhas, Apresentações, "
             "Formulários e Agenda. Inclui letramento digital (login em Chromebooks, navegação e "
             "pesquisa) e é organizada em **Níveis 1, 2 e 3**, com certificados e uma medalha em "
             "formato de quebra-cabeça: uma peça por nível concluído.", "students-laptops"),
            ("Sala Google", "Sala de Aula Invertida", "co_present",
             "Ferramenta digital e espaço físico para aprimorar o ensino-aprendizagem: professores "
             "criam, distribuem e avaliam tarefas; estudantes acessam documentos, vídeos e "
             "questionários em um só lugar, com comunicação fluida e feedback constante.",
             "classroom-teacher"),
            ("Conectando Saberes", "Capacitação continuada", "hub",
             "Rede de aprendizagem colaborativa para professores, alunos e servidores, com cursos "
             "online sobre novas metodologias e tecnologias educacionais — aprendizagem ao longo "
             "da vida.", "conference"),
            ("Alfa Tech", "Alfabetização tecnológica", "auto_stories",
             "Frente voltada ao aprimoramento dos índices educacionais nas avaliações externas, "
             "iniciada com a parceria de Delmiro Gouveia/AL.", "kid-study"),
        ]
        for i, (acr, t, ic, txt, img) in enumerate(programs):
            item = ProjectItem(project=acao, kind="programa", acronym=acr, title=t, icon=ic,
                               text=txt, order=i)
            photo(item.image, img)
            item.save()
        for i, g in enumerate(["students-writing", "kids-smiling", "kid-study", "classroom-teacher"]):
            gi = ProjectImage(project=acao, order=i, caption="")
            photo(gi.image, g)
            gi.save()

        saude = Project.objects.create(
            name="Mais Saúde", slug="mais-saude", area="saude", icon="favorite", color="#6D9AA8",
            order=1, tagline="Gestão da saúde integrada, eficiente e humanizada",
            summary=("Excelência na gestão de serviços de saúde: do atendimento hospitalar e "
                     "ambulatorial às urgências e emergências."),
            body=(
                "A ABCSA apresenta o **Projeto MAIS SAÚDE**, uma iniciativa inovadora e abrangente "
                "que visa elevar a gestão da saúde em diversas áreas de atendimento. Com um "
                "portfólio diversificado de atividades voltadas ao cuidado humano, o projeto foi "
                "concebido para oferecer um serviço **integrado, eficiente e profundamente "
                "humanizado**, alinhado às melhores práticas de gestão e atendimento em saúde."),
            objective=(
                "Otimizar a gestão dos serviços de saúde, assegurando que cada atividade seja "
                "conduzida com excelência — desde o **atendimento hospitalar e ambulatorial** até "
                "os **serviços móveis de urgência e emergência** —, garantindo qualidade, "
                "segurança, inovação nas práticas médicas e apoio à saúde integral da população."),
            impact=(
                "Transformar a maneira como os serviços de saúde são geridos e oferecidos: "
                "eficiência operacional com **humanização no atendimento**, melhores resultados em "
                "saúde, **redução dos tempos de espera** e maior satisfação dos pacientes."),
        )
        photo(saude.cover_image, "health-hospital")
        photo(saude.card_image, "health-doctor")
        saude.save()
        for i, (t, ic, txt) in enumerate([
            ("Atendimento hospitalar e ambulatorial", "local_hospital",
             "Gestão de unidades com foco em qualidade, segurança e acolhimento."),
            ("Urgência e emergência", "emergency", "Apoio à gestão de serviços móveis de urgência."),
            ("Serviços de apoio", "biotech",
             "Laboratório, telemedicina (raio-X), lavanderia hospitalar, medicamentos e gases medicinais."),
            ("Humanização", "health_and_safety", "Gestão robusta e focada no paciente."),
        ]):
            ProjectItem.objects.create(project=saude, kind="objetivo", title=t, icon=ic, text=txt, order=i)
        gi = ProjectImage(project=saude, order=0)
        photo(gi.image, "health-team")
        gi.save()

        gestao = Project.objects.create(
            name="Mais Gestão", slug="mais-gestao", area="gestao", icon="monitoring", color="#3B3F75",
            order=2, tagline="Eficiência, transparência e resultados na gestão pública",
            summary=("Metodologia de gestão integrada para instituições públicas, com foco em "
                     "resultados, transparência e sustentabilidade."),
            body=(
                "O **Projeto MAIS GESTÃO** foi idealizado com o objetivo de proporcionar um avanço "
                "significativo na eficiência e na qualidade da gestão de instituições públicas. A "
                "proposta implementa uma **metodologia inovadora de gestão integrada**, alinhada às "
                "melhores práticas do mercado, para fortalecer a capacidade de tomada de decisão e "
                "de gestão estratégica."),
            objective=(
                "Aprimorar os processos administrativos e operacionais de instituições públicas e "
                "privadas, com foco na otimização de recursos, gestão de pessoas e melhoria "
                "contínua dos serviços prestados à população."),
            impact=(
                "Por meio da integração de novas tecnologias e da capacitação de gestores, a ABCSA "
                "busca construir um **legado de excelência** na administração de recursos e na "
                "entrega de resultados para a sociedade."),
        )
        photo(gestao.cover_image, "gestao-office")
        photo(gestao.card_image, "gestao-dashboard")
        gestao.save()
        for i, (t, ic) in enumerate([
            ("Soluções tecnológicas para otimizar fluxos de trabalho", "account_tree"),
            ("Eficiência na alocação de recursos financeiros e humanos", "savings"),
            ("Capacitações em gestão estratégica e de resultados", "school"),
            ("Práticas sustentáveis e de governança corporativa", "eco"),
            ("Indicadores de desempenho e avaliação contínua", "query_stats"),
        ]):
            ProjectItem.objects.create(project=gestao, kind="objetivo", title=t, icon=ic, order=i)

        cultura = Project.objects.create(
            name="Mais Cultura", slug="mais-cultura", area="cultura", icon="theater_comedy",
            color="#8BC34A", order=3, tagline="A cultura como ferramenta de transformação social",
            summary=("Valorização, preservação e difusão da cultura, com oficinas, eventos e "
                     "resgate de tradições populares."),
            body=(
                "O **Projeto MAIS CULTURA** promove a valorização, a preservação e a disseminação "
                "da cultura em todas as suas formas, contribuindo para o fortalecimento da "
                "identidade cultural local e nacional. Oficinas, exposições, apresentações "
                "artísticas e o resgate de tradições populares oferecem inclusão e acesso à "
                "cultura, especialmente para comunidades carentes."),
            objective=(
                "Fomentar a cultura como ferramenta de transformação social, proporcionando acesso "
                "a diversas formas de expressão artística, promovendo a inclusão, a valorização da "
                "diversidade cultural e o fortalecimento da identidade comunitária."),
            impact=(
                "Democratizar o acesso à arte e à cultura, criando ambientes onde a diversidade "
                "cultural seja reconhecida, valorizada e celebrada."),
        )
        photo(cultura.cover_image, "cultura-theater")
        photo(cultura.card_image, "cultura-dance")
        cultura.save()
        for i, (t, ic) in enumerate([
            ("Oficinas de música, teatro, dança, artes visuais e literatura", "palette"),
            ("Eventos, exposições, feiras e apresentações com talentos locais", "celebration"),
            ("Preservação de tradições e do patrimônio imaterial", "history_edu"),
            ("Acesso gratuito ou a baixo custo para populações de baixa renda", "volunteer_activism"),
            ("Parcerias com escolas para incluir a cultura no currículo", "school"),
            ("Espaços de diálogo sobre diversidade e inclusão", "forum"),
        ]):
            ProjectItem.objects.create(project=cultura, kind="objetivo", title=t, icon=ic, order=i)
        for i, g in enumerate(["cultura-paint", "cultura-concert"]):
            gi = ProjectImage(project=cultura, order=i)
            photo(gi.image, g)
            gi.save()

        for i, (n, slug, tag, ic, url, color, desc) in enumerate([
            ("ABCSA EDUCA", "abcsa-educa", "Universidade Corporativa", "cast_for_education",
             "https://educa.abcsa.org.br/", "#53B04B",
             "Plataforma de cursos EAD **rápidos, gratuitos e certificados**, ministrados por "
             "docentes de elevado nível acadêmico, para o desenvolvimento pessoal e profissional."),
            ("ABCSA CAD", "abcsa-cad", "Sistema de Cadastro e Acompanhamento", "badge",
             "https://cad.abcsa.org.br/", "#6D9AA8",
             "Centraliza o cadastro e o acompanhamento dos participantes dos projetos, com "
             "relatórios e análises detalhadas que dão visão clara do impacto das ações."),
            ("ABCSA PESQ", "abcsa-pesq", "Registro de Pesquisas Educacionais", "query_stats",
             "https://pesq.abcsa.org.br/", "#3B3F75",
             "Coleta, organiza e analisa dados das iniciativas educacionais, garantindo decisões "
             "fundamentadas em evidências e o compartilhamento com parceiros."),
        ]):
            System.objects.create(name=n, slug=slug, tagline=tag, icon=ic, url=url, color=color,
                                  description=desc, order=i)

    def locations(self):
        if Location.objects.exists():
            return
        data = [
            ("Lagoa da Canoa", "AL", "projeto", "educacao", -9.8297, -36.7383,
             "Sala Google · CTG Níveis 1 a 3", "Termo de Fomento nº 001/2023", "Turmas contínuas", 2023,
             "Sala Google na EMEF José Rodrigues Filho, turmas contínuas de CTG, ensino de inglês e mostras de tecnologias emergentes."),
            ("Porto Real do Colégio", "AL", "projeto", "educacao", -10.1856, -36.8400,
             "Robótica e eventos educacionais", "Termo de Colaboração nº 01/2023 – SEMED", "", 2023,
             "Aquisição de equipamentos de informática, kits de robótica e eventos educacionais."),
            ("Traipu", "AL", "projeto", "educacao", -9.9708, -37.0069,
             "CTG e pesquisa diagnóstica", "Termo de Colaboração nº 01/2023", "", 2023,
             "Capacitações em Tecnologias Google, pesquisa diagnóstica e desenvolvimento de softwares."),
            ("Canapi", "AL", "projeto", "educacao", -9.1192, -37.5967,
             "Sistemas educacionais e CTG", "Termo de Fomento nº 01/2023", "", 2023,
             "Implementação de sistemas educacionais, capacitação Google e projetos de engenharia."),
            ("Maragogi", "AL", "projeto", "educacao", -9.0122, -35.2225,
             "Circuito científico", "Termo de Fomento nº 01/2024", "", 2024,
             "Atividades educacionais e montagem de estrutura para o circuito científico."),
            ("Delmiro Gouveia", "AL", "parceria", "educacao", -9.3853, -37.9987,
             "Alfa Tech + CTG", "Termo de Colaboração (30/10/2026)", "+2.500 usuários", 2026,
             "Nova parceria do Mais Ação com alfabetização tecnológica e CTG baseados na BNCC Computação."),
            ("Terra Nova", "BA", "projeto", "saude", -12.3889, -38.6256,
             "Gestão de serviços de saúde", "Editais de saúde", "", 2025,
             "Laboratório, telemedicina, lavanderia hospitalar, medicamentos e gases medicinais."),
            ("Maceió", "AL", "sede", "institucional", -9.6658, -35.7353,
             "Escritório regional", "", "", None, "Av. Mendonça Júnior, 83 · Gruta de Lourdes."),
            ("Belo Horizonte", "MG", "sede", "institucional", -19.9373, -43.9345,
             "Sede · Savassi", "", "", None, "Rua Rio Grande do Norte, 1560 · Savassi."),
            ("São Gonçalo dos Campos", "BA", "sede", "institucional", -12.4331, -38.9667,
             "Escritório regional", "", "", None, "R. Campos Sales, 16 · Centro."),
        ]
        for i, (n, uf, k, a, lat, lng, head, inst, metric, since, desc) in enumerate(data):
            Location.objects.create(name=n, uf=uf, kind=k, area=a, latitude=lat, longitude=lng,
                                    headline=head, instrument=inst, metric=metric, since=since,
                                    description=desc, order=i)

    def news(self):
        if Post.objects.exists():
            return
        edu = Category.objects.create(name="Educação", slug="educacao", color="#53B04B")
        Category.objects.create(name="Saúde", slug="saude", color="#6D9AA8")
        items = json.loads((SEED / "news.json").read_text(encoding="utf-8"))
        for i, it in enumerate(items):
            body = it["body"].strip()
            first = body.split("\n\n")[0]
            loc = "Delmiro Gouveia/AL" if "Delmiro" in it["title"] else (
                "Traipu/AL" if "Traipu" in it["title"] else "Lagoa da Canoa/AL")
            post = Post(title=it["title"].replace(" - ", " – "), category=edu,
                        published_at=datetime.fromisoformat(it["date"]),
                        excerpt=(first[:260].rsplit(" ", 1)[0] + "…") if len(first) > 260 else first,
                        body=body, location=loc, is_featured=i < 3)
            if it.get("cover"):
                src = SEED / "news" / it["cover"]
                with src.open("rb") as fh:
                    post.cover.save(src.name, File(fh), save=False)
            post.save()

    def transparency(self):
        t = TransparencyPage.load()
        t.title = "Transparência"
        t.intro = ("Atuamos com **total transparência, integridade e responsabilidade**. Aqui você "
                   "encontra nossos documentos constitutivos, regularidade fiscal, termos de "
                   "parceria, atestados de capacidade técnica e todos os editais e avisos.")
        t.lgpd_text = "Nossa política de proteção de dados pessoais, em conformidade com a Lei 13.709/2018."
        t.compliance_text = "Programa de integridade, código de conduta e canais de comunicação."
        t.notices_intro = ("Avisos de aquisição e de contratação publicados para cada parceria, "
                           "organizados por município.")
        t.save()
        if DocumentGroup.objects.exists():
            return
        data = json.loads((SEED / "transparency.json").read_text(encoding="utf-8"))
        for i, g in enumerate(data["groups"]):
            grp = DocumentGroup.objects.create(name=g["name"], icon=g["icon"], order=i)
            for j, d in enumerate(g["docs"]):
                Document.objects.create(group=grp, title=d["title"], url=d["url"], order=j)
        for i, m in enumerate(data["municipalities"]):
            mun = Municipality.objects.create(name=m["name"], uf=m["uf"], slug=slugify(m["name"]),
                                              order=i)
            for j, n in enumerate(m["notices"]):
                Notice.objects.create(municipality=mun, kind=n["kind"], title=n["title"],
                                      url=n["url"], published_on=n["date"], order=j)

    def pages(self):
        if Page.objects.exists():
            return
        page = Page.objects.create(
            title="Seja um parceiro", slug="seja-parceiro", kicker="Parcerias",
            subtitle=("Como municípios e instituições podem levar os projetos da ABCSA para suas "
                      "comunidades."))
        photo(page.hero_image, "auditorium")
        page.save()
        PageBlock.objects.create(
            page=page, layout="split_right", order=0, kicker="Modelo de atuação",
            title="Parcerias formais, transparentes e com resultados",
            body=("A ABCSA atua por meio de **Termos de Fomento, Termos de Colaboração e "
                  "Contratos**, conforme o Marco Regulatório das Organizações da Sociedade Civil. "
                  "Cada parceria tem plano de trabalho, metas, prestação de contas e publicação de "
                  "todos os avisos de aquisição e contratação."),
            button_label="Ver documentação", button_url="/transparencia/documentacao/")
        PageBlock.objects.create(
            page=page, layout="cards", order=1, kicker="Etapas", title="Do diagnóstico ao impacto",
            items=("Diagnóstico | Pesquisa e levantamento das necessidades da rede | query_stats\n"
                   "Plano de trabalho | Metas, indicadores e cronograma pactuados | assignment\n"
                   "Implantação | Infraestrutura, equipamentos e plataformas | construction\n"
                   "Formação | Capacitação de alunos, professores e gestores | school\n"
                   "Acompanhamento | Mentoria, suporte técnico e avaliação contínua | monitoring"))
        PageBlock.objects.create(
            page=page, layout="cta", order=2, dark=True,
            title="Leve o Projeto Mais Ação para a sua cidade",
            body="Converse com nossa equipe e conheça o plano de trabalho ideal para sua rede.",
            button_label="Fale conosco", button_url="/contato/")

    def presentation(self):
        Presentation.load()
        if Slide.objects.exists():
            return
        acao = Project.objects.filter(slug="mais-acao").first()
        slides = [
            dict(kind="cover", theme="dark", kicker="Apresentação institucional",
                 title="Associação Brasileira de Consciência Socioambiental",
                 subtitle="Educação que transforma comunidades em todo o Brasil."),
            dict(kind="statement", theme="green", kicker="Nosso propósito",
                 title="A educação é o alicerce de uma sociedade mais justa, equitativa e próspera."),
            dict(kind="about", theme="light", kicker="Quem somos",
                 title="Organização social sem fins lucrativos",
                 body=("Atuamos com **segurança, confiabilidade e transparência**, estabelecendo "
                       "parcerias sólidas com a administração pública para entregar serviços de "
                       "excelência em **educação**, saúde, gestão, tecnologia e cultura."),
                 image_name="students-laptops"),
            dict(kind="purpose", theme="dark", kicker="Missão & Visão",
                 title="Por que existimos"),
            dict(kind="values", theme="light", kicker="Valores", title="O que nos orienta"),
            dict(kind="map", theme="dark", kicker="Presença territorial",
                 title="Onde a ABCSA está",
                 subtitle=("Projetos em execução em Alagoas e na Bahia, com escritórios em Belo "
                           "Horizonte, Maceió e São Gonçalo dos Campos.")),
            dict(kind="stats", theme="green", kicker="O Mais Ação em números",
                 title="Impacto medido em pessoas"),
            dict(kind="projects", theme="light", kicker="Áreas de atuação",
                 title="Quatro projetos, um propósito"),
            dict(kind="project", theme="image", kicker="Projeto carro-chefe",
                 title="Mais Ação", project=acao, image_name="hero-classroom",
                 subtitle="Tecnologia, formação e inovação pedagógica para redes municipais."),
            dict(kind="systems", theme="dark", kicker="Plataformas próprias",
                 title="Tecnologia a serviço da gestão educacional"),
            dict(kind="model", theme="light", kicker="Modelo de atuação",
                 title="Do diagnóstico ao impacto",
                 items=("Diagnóstico | Pesquisa e levantamento das necessidades da rede (ABCSA PESQ)\n"
                        "Parceria formal | Termo de Fomento ou de Colaboração, com plano de trabalho\n"
                        "Implantação | Infraestrutura, Chromebooks e Salas Google\n"
                        "Formação | CTG, Conectando Saberes e ABCSA EDUCA\n"
                        "Acompanhamento | ABCSA CAD, indicadores e prestação de contas")),
            dict(kind="governance", theme="dark", kicker="Governança & Transparência",
                 title="Credibilidade construída com ética",
                 body=("Diretoria, Conselho de Administração e Conselho Fiscal. Estatuto, "
                       "certidões negativas, termos de parceria, atestados de capacidade técnica e "
                       "todos os editais publicados no portal de transparência.")),
            dict(kind="contact", theme="green", kicker="Vamos juntos?",
                 title="Leve a ABCSA para a sua cidade",
                 subtitle="Converse com nossa equipe e transforme a educação da sua rede."),
        ]
        for i, s in enumerate(slides):
            image_name = s.pop("image_name", None)
            slide = Slide(order=i, **s)
            if image_name:
                photo(slide.image, image_name)
            slide.save()
