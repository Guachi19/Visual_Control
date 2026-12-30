# Documentación original de test_media_pinch.py.
"""Transiciones reales de la FSM con yemas próximas y coordenadas de cámara."""
# Importa TestCase desde unittest.
from unittest import TestCase

# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine desde application.controls.
from application.controls import Engine
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa frame desde tests.test_shared_desktop.
from tests.test_shared_desktop import frame


# touch — Simula el contacto de las puntas en la prueba.
# Parámetro side → lado elegido para la operación.
# Parámetro x por defecto 0.5 → coordenada horizontal.
# Parámetro gap por defecto 0.33 → distancia entre los dedos.
# Parámetro swap por defecto False → indica si se intercambia la asignación izquierda/derecha.
# Llamadas directas según la ruta que se tome → frame, hand_slots.
# Retornos explícitos → sample.
def touch(side,x=.5,gap=.33,swap=False):
    # Llama a «frame» con «lx=x, rx=x». Asigna el resultado a «sample».
    sample=frame(lx=x,rx=x)
    # Lee de «hand_slots(swap)» la selección «side == 'right'». Asigna el resultado a «slot».
    slot=hand_slots(swap)[side=='right']
    # Lee de «sample[1]» la selección «slot». Asigna el resultado a «hand».
    hand=sample[1][slot]
    # El meñique se dobla hacia la palma. Las yemas detectadas no coinciden.
    # Usa «(x, 0.55)». Asigna el resultado a «hand[20, :2]».
    hand[20,:2]=(x,.55)
    # Usa «(x + gap * 0.15, 0.55)». Asigna el resultado a «hand[4, :2]».
    hand[4,:2]=(x+gap*.15,.55)
    # Entrega «sample» al código que llamó a la función.
    return sample


# MediaPinchTests — Agrupa los casos que comprueban media pinch.
# Hereda de TestCase.
# Métodos definidos aquí → step, test_either_hand_any_third_in_both_views,
# test_one_missing_frame_then_hysteresis, test_simultaneous_hands_latch_until_both_open,
# test_no_switch_for_clicks_levels_or_short_contact.
class MediaPinchTests(TestCase):
    # MediaPinchTests.step — Avanza la simulación con una entrada controlada y recoge su efecto.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro t → interviene en «return
    # self.engine.step(sample,t,(1920,1080),dict(DEFAULTS,hidden=hidden,swap…».
    # Parámetro hidden por defecto True → indica si el panel principal está oculto.
    # Parámetro swap por defecto False → indica si se intercambia la asignación izquierda/derecha.
    # Llamadas directas según la ruta que se tome → self.engine.step, dict.
    # Retornos explícitos → self.engine.step(sample, t, (1920, 1080), dict(DEFAULTS, hidden=hidden,
    # swap_hands=swap…
    def step(self,sample,t,hidden=True,swap=False):
        # Llama a «self.engine.step» con «sample, t, (1920, 1080), dict(DEFAULTS, hidden=hidden,
        # swap_hands=swap), 'multimedia'» y devuelve el resultado.
        return self.engine.step(sample,t,(1920,1080),dict(DEFAULTS,hidden=hidden,swap_hands=swap),'multimedia')

    # MediaPinchTests.test_either_hand_any_third_in_both_views — Comprueba el siguiente comportamiento. Ambas
    # manos y tercios en las dos vistas.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → self.subTest, Engine, touch, launch, self.assertEqual,
    # round, self.assertTrue.
    # Al terminar normalmente devuelve None.
    def test_either_hand_any_third_in_both_views(self):
        # Recorre «('left', 'right')» y asigna cada elemento a «side».
        for side in ('left','right'):
            # Recorre «(True, False)» y asigna cada elemento a «hidden».
            for hidden in (True,False):
                # Recorre «(True, False)» y asigna cada elemento a «swap».
                for swap in (True,False):
                    # Recorre «(0.2, 0.5, 0.8)» y asigna cada elemento a «x».
                    for x in (.2,.5,.8):
                        # Usa «self.subTest(side=side, hidden=hidden, swap=swap, x=x)» durante el bloque y
                        # ejecuta su salida incluso si hay un error.
                        with self.subTest(side=side,hidden=hidden,swap=swap,x=x):
                            # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
                            self.engine=Engine(None)
                            # Llama a «touch» con «side, x, swap=swap». Asigna el resultado a «sample».
                            sample=touch(side,x,swap=swap)
                            # Prepara una función que evaluará «self.step(sample, t, hidden, swap)» cuando se
                            # invoque. Asigna el resultado a «launch».
                            launch=lambda t:self.step(sample,t,hidden,swap)
                            # Recorre «(0, 0.07)» y asigna cada elemento a «t».
                            for t in (0,.07):
                                # Llama a «launch» con «t». Asigna el resultado a «(status, events)».
                                status,events=launch(t)
                                # Exige igualdad entre el resultado y el valor esperado mediante
                                # «self.assertEqual» con «events, []».
                                self.assertEqual(events,[])
                                # Exige igualdad entre el resultado y el valor esperado mediante
                                # «self.assertEqual» con «status['pinch']['hand'], side».
                                self.assertEqual(status['pinch']['hand'],side)
                                # Exige igualdad entre el resultado y el valor esperado mediante
                                # «self.assertEqual» con «status['pinch']['progress'], round(t / 0.14 * 100)».
                                self.assertEqual(status['pinch']['progress'],round(t/.14*100))
                            # Llama a «launch» con «0.16». Asigna el resultado a «(status, events)».
                            status,events=launch(.16)
                            # Exige igualdad entre el resultado y el valor esperado mediante
                            # «self.assertEqual» con «events, [('submode', 'arrows')]».
                            self.assertEqual(events,[('submode','arrows')])
                            # Exige que la condición sea verdadera mediante «self.assertTrue» con
                            # «status['pinch']['accepted']».
                            self.assertTrue(status['pinch']['accepted'])
                            # Exige igualdad entre el resultado y el valor esperado mediante
                            # «self.assertEqual» con «launch(0.8)[1], []».
                            self.assertEqual(launch(.8)[1],[])

    # MediaPinchTests.test_one_missing_frame_then_hysteresis — Comprueba el siguiente comportamiento. Pérdida
    # breve y umbrales de entrada y salida.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → Engine, touch, frame, self.assertEqual, self.step,
    # enumerate.
    # Al terminar normalmente devuelve None.
    def test_one_missing_frame_then_hysteresis(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
        self.engine=Engine(None)
        # Recorre «[(0, touch('left')), (0.06, frame(lp=None)), (0.08, touch('left', gap=0.42))]» y asigna
        # cada elemento a «(t, sample)».
        for t,sample in [(0,touch('left')),(.06,frame(lp=None)),(.08,touch('left',gap=.42))]:
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(sample, t)[1], []».
            self.assertEqual(self.step(sample,t)[1],[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(touch('left'), 0.16)[1], [('submode', 'arrows')]».
        self.assertEqual(self.step(touch('left'),.16)[1],[('submode','arrows')])
        # Recorre «enumerate((0.45, 0.48, 0.3, 0.44, 0.31))» y asigna cada elemento a «(i, gap)».
        for i,gap in enumerate((.45,.48,.3,.44,.31)):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(touch('left', gap=gap), 0.3 + i * 0…, []».
            self.assertEqual(self.step(touch('left',gap=gap),.3+i*.15)[1],[])
        # Llama a «self.step» con «sample ← frame(), t ← 1.2».
        self.step(frame(),1.2)
        # Llama a «self.step» con «sample ← touch('right'), t ← 1.3».
        self.step(touch('right'),1.3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(touch('right'), 1.5)[1], [('submode', 'player')]».
        self.assertEqual(self.step(touch('right'),1.5)[1],[('submode','player')])

    # MediaPinchTests.test_simultaneous_hands_latch_until_both_open — Comprueba el siguiente comportamiento.
    # Bloqueo hasta abrir las dos pinzas.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → Engine, touch, self.assertEqual, self.step.
    # Al terminar normalmente devuelve None.
    def test_simultaneous_hands_latch_until_both_open(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
        self.engine=Engine(None)
        # Llama a «touch» con «side ← 'left'». Asigna el resultado a «both».
        both=touch('left')
        # Lee de «touch('right')[1]» la selección «0». Asigna el resultado a «both[1][0]».
        both[1][0]=touch('right')[1][0]
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(both, 0)[1], []».
        self.assertEqual(self.step(both,0)[1],[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(both, 0.16)[1], [('submode', 'arrows')]».
        self.assertEqual(self.step(both,.16)[1],[('submode','arrows')])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(touch('left'), 0.4)[1], []».
        self.assertEqual(self.step(touch('left'),.4)[1],[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(touch('left'), 0.7)[1], []».
        self.assertEqual(self.step(touch('left'),.7)[1],[])

    # MediaPinchTests.test_no_switch_for_clicks_levels_or_short_contact — Comprueba el siguiente
    # comportamiento. Rechazo de clic, niveles y contacto corto.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → Engine, self.step, touch, frame, self.assertEqual,
    # self.assertFalse, status.get, self.assertNotIn.
    # Al terminar normalmente devuelve None.
    def test_no_switch_for_clicks_levels_or_short_contact(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
        self.engine=Engine(None)
        # Llama a «self.step» con «sample ← touch('left'), t ← 0».
        self.step(touch('left'),0)
        # Llama a «self.step» con «sample ← frame(), t ← 0.04».
        self.step(frame(),.04)
        # Llama a «self.step» con «sample ← frame(), t ← 0.3».
        self.step(frame(),.3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.engine.media.sub, 'levels'».
        self.assertEqual(self.engine.media.sub,'levels')
        # Recorre «(8, 12, 16)» y asigna cada elemento a «tip».
        for tip in (8,12,16):
            # Llama a «frame» sin pasar argumentos. Asigna el resultado a «sample».
            sample=frame()
            # Lee de «sample[1]» la selección «(0, tip)». Asigna el resultado a «sample[1][0, 4]».
            sample[1][0,4]=sample[1][0,tip]
            # Recorre «(tip, tip + 0.3)» y asigna cada elemento a «t».
            for t in (tip,tip+.3):
                # Llama a «self.step» con «sample, t». Asigna el resultado a «(status, events)».
                status,events=self.step(sample,t)
                # Exige que la condición sea falsa mediante «self.assertFalse» con «status.get('pinch')».
                self.assertFalse(status.get('pinch'))
                # Llama a «self.assertNotIn» con «'submode', [e[0] for e in events]».
                self.assertNotIn('submode',[e[0] for e in events])
        # Asigna «'volume'» a «self.engine.media.side».
        self.engine.media.side='volume'
        # Recorre «(20, 20.2)» y asigna cada elemento a «t».
        for t in (20,20.2):
            # Llama a «self.step» con «sample ← touch('left'), t». Asigna el resultado a «(status, events)».
            status,events=self.step(touch('left'),t)
            # Exige que la condición sea falsa mediante «self.assertFalse» con «status.get('pinch')».
            self.assertFalse(status.get('pinch'))
            # Llama a «self.assertNotIn» con «'submode', [e[0] for e in events]».
            self.assertNotIn('submode',[e[0] for e in events])
