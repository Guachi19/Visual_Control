"""Transiciones reales de la FSM con yemas próximas y coordenadas de cámara."""
from unittest import TestCase

from app.preferences import DEFAULTS
from application.controls import Engine
from application.live_gestures import hand_slots
from tests.test_shared_desktop import frame


# Simula el contacto de las puntas en la prueba.
def touch(side,x=.5,gap=.33,swap=False):
    sample=frame(lx=x,rx=x)
    slot=hand_slots(swap)[side=='right']
    hand=sample[1][slot]
    # El meñique se dobla hacia la palma. Las yemas detectadas no coinciden.
    hand[20,:2]=(x,.55)
    hand[4,:2]=(x+gap*.15,.55)
    return sample


# Agrupa los casos que comprueban media pinch.
class MediaPinchTests(TestCase):
    # Avanza la simulación con una entrada controlada y recoge su efecto.
    def step(self,sample,t,hidden=True,swap=False):
        return self.engine.step(sample,t,(1920,1080),dict(DEFAULTS,hidden=hidden,swap_hands=swap),'multimedia')

    # Comprueba el siguiente comportamiento. Ambas manos y tercios en las dos vistas.
    def test_either_hand_any_third_in_both_views(self):
        for side in ('left','right'):
            for hidden in (True,False):
                for swap in (True,False):
                    for x in (.2,.5,.8):
                        with self.subTest(side=side,hidden=hidden,swap=swap,x=x):
                            self.engine=Engine(None)
                            sample=touch(side,x,swap=swap)
                            launch=lambda t:self.step(sample,t,hidden,swap)
                            for t in (0,.07):
                                status,events=launch(t)
                                self.assertEqual(events,[])
                                self.assertEqual(status['pinch']['hand'],side)
                                self.assertEqual(status['pinch']['progress'],round(t/.14*100))
                            status,events=launch(.16)
                            self.assertEqual(events,[('submode','arrows')])
                            self.assertTrue(status['pinch']['accepted'])
                            self.assertEqual(launch(.8)[1],[])

    # Comprueba el siguiente comportamiento. Pérdida breve y umbrales de entrada y salida.
    def test_one_missing_frame_then_hysteresis(self):
        self.engine=Engine(None)
        for t,sample in [(0,touch('left')),(.06,frame(lp=None)),(.08,touch('left',gap=.42))]:
            self.assertEqual(self.step(sample,t)[1],[])
        self.assertEqual(self.step(touch('left'),.16)[1],[('submode','arrows')])
        for i,gap in enumerate((.45,.48,.3,.44,.31)):
            self.assertEqual(self.step(touch('left',gap=gap),.3+i*.15)[1],[])
        self.step(frame(),1.2)
        self.step(touch('right'),1.3)
        self.assertEqual(self.step(touch('right'),1.5)[1],[('submode','player')])

    # Comprueba el siguiente comportamiento. Bloqueo hasta abrir las dos pinzas.
    def test_simultaneous_hands_latch_until_both_open(self):
        self.engine=Engine(None)
        both=touch('left')
        both[1][0]=touch('right')[1][0]
        self.assertEqual(self.step(both,0)[1],[])
        self.assertEqual(self.step(both,.16)[1],[('submode','arrows')])
        self.assertEqual(self.step(touch('left'),.4)[1],[])
        self.assertEqual(self.step(touch('left'),.7)[1],[])

    # Comprueba el siguiente comportamiento. Rechazo de clic, niveles y contacto corto.
    def test_no_switch_for_clicks_levels_or_short_contact(self):
        self.engine=Engine(None)
        self.step(touch('left'),0)
        self.step(frame(),.04)
        self.step(frame(),.3)
        self.assertEqual(self.engine.media.sub,'levels')
        for tip in (8,12,16):
            sample=frame()
            sample[1][0,4]=sample[1][0,tip]
            for t in (tip,tip+.3):
                status,events=self.step(sample,t)
                self.assertFalse(status.get('pinch'))
                self.assertNotIn('submode',[e[0] for e in events])
        self.engine.media.side='volume'
        for t in (20,20.2):
            status,events=self.step(touch('left'),t)
            self.assertFalse(status.get('pinch'))
            self.assertNotIn('submode',[e[0] for e in events])
