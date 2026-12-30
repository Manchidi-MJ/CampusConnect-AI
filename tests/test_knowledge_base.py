import main


def ids(q):
    return [a["id"] for a in main.retrieve_articles(q)]


def test_course():
    assert ids("How do I register for my university modules in CampusNet?") == ["course-registration"]


def test_advising():
    assert ids("I want to change my study plan and discuss my major. Who should I contact?") == ["academic-advising"]


def test_registrar():
    assert ids("How can I request an official academic transcript from my university?") == ["registrar-services"]


def test_alt_wording():
    assert "course-registration" in ids("I need to sign up for my courses.")
    assert "course-registration" in ids("I need help choosing my modules.")
    assert "academic-advising" in ids("I want to speak to someone about my academic progress.")
    assert "registrar-services" in ids("I need an official record of my grades.")


def test_unsupported():
    for q in [
        "What is the exact tuition fee for next semester?",
        "What is the examination registration deadline?",
        "What is the university accommodation deposit?",
        "How do I cook pasta?",
        "What is the weather tomorrow?",
    ]:
        assert ids(q) == []


def test_empty():
    assert main.retrieve_articles("") == []
    assert main.retrieve_articles("   ") == []
