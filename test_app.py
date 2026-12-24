from streamlit.testing.v1 import AppTest
def check():
    a=AppTest.from_file('app.py',default_timeout=15).run()
    def metric(i=0):
        assert not a.exception and len(a.metric)==6
        return a.metric[i].value
    assert metric()=='29,343' and metric(3)=='₹-21.52'
    a.sidebar.selectbox[0].select('Hyderabad').run()
    assert metric()=='5,061' and metric(3)=='₹-52.14'
    a.sidebar.selectbox[4].select('SHYD00').run()
    assert metric()=='1,260'
    a.sidebar.selectbox[0].select('All').run()
    a.sidebar.selectbox[2].select(1).run()
    assert metric()=='3,946'
    a.sidebar.selectbox[2].select(0).run()
    a.sidebar.selectbox[3].select('control').run()
    assert metric()=='13,589'
    a.sidebar.selectbox[3].select('free_delivery').run()
    assert metric()=='15,754'
    a.sidebar.selectbox[3].select('All').run()
    a.sidebar.selectbox[1].select('Day').run()
    assert metric()=='144,383'
    a.sidebar.selectbox[1].select('All').run()
    assert metric()=='173,726'
    a.chat_input[0].set_value('what is our margin?').run()
    assert not a.exception and len(a.chat_message)==2
    print('8 filter states and chat passed.')
if __name__=='__main__':check()

if __name__=='__main__':
    app=AppTest.from_file('app.py',default_timeout=20).run()
    assert any('631,513.43' in m.value for m in app.markdown)
    app.slider[0].set_value(50).run()
    assert any('83,105.50' in m.value for m in app.markdown)
    for question,expected in [('Rank cities','Bengaluru'),('Which city has the most orders?','Bengaluru · Night · 10,070'),('Compare day vs night AOV in Mumbai','Mumbai · Day'),('lowest margin city','Hyderabad · Night · ₹-52.14'),('break even','47.2')]:
        app.chat_input[0].set_value(question).run()
        assert not app.exception and expected in app.session_state.thread[-1][1], question
    app.sidebar.selectbox[0].select('Gurugram').run()
    assert app.metric[1].value=='₹24.70 L' and not app.session_state.thread
    assert len([x for x in app.expander if x.label.startswith('Q')])==12
    print('Scenario, rankings, comparisons, chat reset, GMV and SQL evidence passed.')
    app.sidebar.selectbox[0].select('All').run()
    for question,first in [('Which city loses the most?', 'Gurugram · Night · ₹-265,379.95'),
                           ('Which city loses the most per order?', 'Hyderabad · Night · ₹-52.14'),
                           ('Most negative margin per night order?', 'Hyderabad · Night · ₹-52.14')]:
        app.chat_input[0].set_value(question).run()
        answer=app.session_state.thread[-1][1]
        assert answer.split('\n\n- ')[1]==first, answer
    print('All three loss rankings passed.')
