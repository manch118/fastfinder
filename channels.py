# Список рабочих каналов для поиска вакансий
# Фокус: Python все уровни, vibe/AI coder, остальные IT только junior/trainee.

CIS_CHANNELS = [
    "devs_kz",
    "it_almaty",
    "it_minsk",
    "it_moscow",
    "remoteok",
    "justremote",
    "workingnomads",
    "remote_co",
    "remoters",
    "jobs_in_it_remoute",
    "jobs_juniors_remote",
    "remote_it_jobs",
    "cchellowork",
    "it_jobs_remote",
    "remote_qa_jobs",
    "remote_jobs_ru",
    "remote_jobsz",
    "itjobs_nocode",
    "itjobs",
    "hot_itjobs",
    "itjobsinam",
    "jobforjunior",
    "qa_jobs",
    "ai_vakansiiq",
    "sysforce_freelance",
    "Koteyka_Freelancer",
    "birzha_frilansaq",
    "itfreelancers",
    "teletoloka",
    "ipomogator",
    "normrabota",
    "naudalenkebro",
    "webfrl",
    "distantsiya",
    "workzavr",
    "freelancetaverna",
    "projector_digital",
    "freelansim_ru",
    "python_job",
    "python_jobs_ru",
    "devops_jobs_ru",
    "job_python",
    "devjobs",
    "proglib_jobs",
    "career_habr",
    "itmozg",
    "vacancies_it",
    "job4you",
    "remote_developers",
    "coders_jobs",
    "data_science_jobs",
    "remotejobss",
    "freelance_today",
    "PhpGeeksJunior",
    "supapro",
    "ProCxx",
    "Gogolang",
    "mlengineering",
    "datascience_jobs",
    "digitalnomadjobs",
    "techfreelance",
    "web3jobs",
    "startupjobs",
    "itjobsglobal",
    "dailyhunt",
    "cybersecurityjobs",
    "blockchainfreelance",
    "defijobs",
    "python_jobs",
    "javascript_jobs",
    "nodejs_jobs",
    "backend_jobs",
    "frontend_jobs",
    "devops_jobs",
    "mobile_jobs",
    "ai_jobs",
    "data_jobs",
    "golang_jobs",
    "rust_jobs",
    "typescript_jobs",
    "vue_jobs",
    "angular_jobs",
    "django_jobs",
    "kubernetes_jobs",
    "aws_jobs",
    "blockchain_jobs",
    "crypto_jobs",
    "startup_jobs",
    "developer_jobs",
    "engineering_jobs",
    "remotejobsnow",
    "globaltechjobs",
    "digitalnomadhub",
    "remoteworkershub",
    "freelancedevelopers",
    "digitalworkforce",
    "techremotejobs",
    "freelancetech",
    "remotejobshub",
    "remoteworkglobal",
    "remoteworkpro",
    "pydevjob",
    "ru_pythonjobs",
    "jobrocket_python",
    "rabota_razrabotchikc",
    "pythonrabota",
    "python_djangojobs",
    "p_rabota",
    "python_django_job",
    "Python_Jbs",
    "RabotaPython",
    "pythonjobz",
    "remote_python_jobs",
    "python_vacancy",
    "python_vacancies",
    "talentojobs",
    "job_it_junior",
    "junior_v_it",
    "young_june",
    "juniors_rabota_jobs",
    "junior_it1",
    "jun_qa",
    "juniorqa1",
    "qajuniors",
    "jobforqa",
    "forallqa",
    "qa_rab",
    "jobsearchgod",
    "razrabsjobs",
    "forfrontend",
    "foranalysts",
    "alljvmjobs",
    "jobfortm",
    "jobforpm",
    "jobfordevops",
    "fordevops",
    "junior_it_jobs",
    "qa_junior_jobs",
    "developerremotejobs",
    "Remoteit",
    "remotejun",
    "yojob",
    "relocatesme",
    "remote_developer_jobs",
    "remote_devs",
    "remotedevjobs",
    "remote_frontend_jobs",
    "wwjobs",
    "it_jobs_worldwide",
    "it_vakansii_jobs",
    "remoteweb3jobs",
]

USA_CHANNELS = []
EUROPE_CHANNELS = []
ASIA_CHANNELS = []
SPECIALIZED_CHANNELS = []
ARMENIA_CHANNELS = []
GLOBAL_CHANNELS = []


def _dedupe(channels):
    seen = set()
    result = []
    for channel in channels:
        if channel not in seen:
            seen.add(channel)
            result.append(channel)
    return result


DEFAULT_CHANNELS = _dedupe(CIS_CHANNELS + ARMENIA_CHANNELS + GLOBAL_CHANNELS)
ALL_CHANNELS = DEFAULT_CHANNELS

REGION_MAP = {
    'cis': CIS_CHANNELS,
    'armenia': ARMENIA_CHANNELS,
    'global': GLOBAL_CHANNELS,
    'all': ALL_CHANNELS,
}


if __name__ == "__main__":
    print("=" * 50)
    print("СТАТИСТИКА КАНАЛОВ")
    print("=" * 50)
    print(f"СНГ: {len(CIS_CHANNELS)} каналов")
    print(f"Армения: {len(ARMENIA_CHANNELS)} каналов")
    print(f"Глобальные: {len(GLOBAL_CHANNELS)} каналов")
    print("=" * 50)
    print(f"ВСЕГО: {len(ALL_CHANNELS)} каналов")
    print(f"ПО УМОЛЧАНИЮ: {len(DEFAULT_CHANNELS)} каналов")
    print("=" * 50)
