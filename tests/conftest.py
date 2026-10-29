

# Week 6 intermediate-proposal replay requires the original archived resources
# and the matching historical human-arm provenance checkout. The portable final
# release and contamination tests run normally; this opt-in does not run Qwen.
def pytest_addoption(parser):
    parser.addoption('--week6-historical', action='store_true', default=False,
                     help='Collect dated intermediate Week 6 audit replay tests (external resources required).')


def pytest_ignore_collect(collection_path, config):
    name = collection_path.name
    historical = (name.startswith('test_week6_') and name not in {
        'test_week6_frozen_release.py', 'test_week6_approval_handoff.py'}) or name == 'test_proposed_foils.py'
    if historical and not config.getoption('--week6-historical'):
        return True
    return None
