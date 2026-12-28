// Lector de ondas: mide una señal 250 veces por segundo y la envía por USB.
//
// Pensado para Arduino Uno Mini (ATmega328P, 5 V, conversor de 10 bits).
//
// Conexión del AD8232:  GND a GND | 3.3V a 3.3V (nunca a 5V) | OUTPUT a A0
//                       LO+ a D10 | LO- a D11 | SDN sin conectar
//
// Cada muestra es una línea:  $numero,valor,suelto*CONTROL
//   numero   contador de 0 a 65535 que vuelve a empezar; sirve para ver pérdidas
//   valor    lectura del conversor, de 0 a 1023
//   suelto   1 si el AD8232 avisa que hay un electrodo suelto
//   CONTROL  XOR de los caracteres entre $ y *, en hexadecimal
// Al arrancar, o al recibir una 'i', envía una línea "#" con su configuración.

// Pon 0 para probar con otro sensor analógico en A0, sin el AD8232.
#ifndef USA_AD8232
#define USA_AD8232 1
#endif

#ifndef __AVR_ATmega328P__
#error "Este código es para placas con ATmega328P, como el Uno Mini. Para otra hay que revisar pines, voltaje y bits."
#endif

const uint8_t PIN_SENAL = A0;
const uint8_t PIN_LO_MAS = 10;
const uint8_t PIN_LO_MENOS = 11;

const uint16_t MUESTRAS_POR_SEGUNDO = 250;
const uint32_t PERIODO_US = 1000000UL / MUESTRAS_POR_SEGUNDO;

uint32_t proxima;
uint16_t numero = 0;

void enviarConfiguracion() {
  Serial.print(F("#lector=1;hz="));
  Serial.print(MUESTRAS_POR_SEGUNDO);
  Serial.print(F(";bits=10;vref_mv=5000;sensor="));
  Serial.println(USA_AD8232 ? F("ad8232") : F("otro"));
}

void enviarMuestra(uint16_t n, uint16_t valor, uint8_t suelto) {
  char linea[24];
  snprintf(linea, sizeof(linea), "$%u,%u,%u", n, valor, suelto);
  uint8_t control = 0;
  for (char *c = linea + 1; *c; c++) control ^= (uint8_t)*c;
  char cierre[6];
  snprintf(cierre, sizeof(cierre), "*%02X", control);
  Serial.print(linea);
  Serial.println(cierre);
}

void setup() {
  Serial.begin(115200);
#if USA_AD8232
  pinMode(PIN_LO_MAS, INPUT);
  pinMode(PIN_LO_MENOS, INPUT);
#endif
  analogRead(PIN_SENAL);  // la primera lectura del conversor no es confiable
  enviarConfiguracion();
  proxima = micros();
}

void loop() {
  if (Serial.available() && Serial.read() == 'i') enviarConfiguracion();

  uint32_t ahora = micros();
  if ((int32_t)(ahora - proxima) < 0) return;

  // Si algo demoró más de un período, se saltan números para que se note.
  while (ahora - proxima >= PERIODO_US) {
    proxima += PERIODO_US;
    numero++;
  }
  proxima += PERIODO_US;

  uint16_t valor = analogRead(PIN_SENAL);
  uint8_t suelto = 0;
#if USA_AD8232
  suelto = digitalRead(PIN_LO_MAS) || digitalRead(PIN_LO_MENOS);
#endif
  enviarMuestra(numero++, valor, suelto);
}
