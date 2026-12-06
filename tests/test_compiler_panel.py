from gui.compiler_panel import phase_states

def test_pipeline_states_follow_compilation_progress():
    initial=phase_states()
    assert set(initial.values())=={'pending'}
    failed=phase_states('semantic')
    assert failed['source']=='success'
    assert failed['lexer']=='success'
    assert failed['parser']=='success'
    assert failed['semantic']=='failed'
    assert failed['ir']=='pending'
    success=phase_states('success')
    assert set(success.values())=={'success'}
