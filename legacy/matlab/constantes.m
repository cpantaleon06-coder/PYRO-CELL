function C = constantes()
%CONSTANTES Constantes del balance de masa y energia de la corriente de sargazo.
%   C = constantes() devuelve un struct con todas las constantes que usa sargazo.m.
%
%   RECONSTRUCCION (dic. 2026): el archivo original constantes.mlx no se publico en
%   este repositorio. Este archivo se reconstruyo a partir del primer modelo web
%   (torre de 1,500 kg/dia, 82 % de humedad). La planta actual es la linea modular y
%   sus cifras salen de pyrocell/params/registry.yaml, no de aqui.
%
%   Las marcadas "decision propia" o "estimacion propia" no vienen de ningun estudio
%   citado: son elecciones de diseno del proyecto.

%% Planta de referencia (PLANT_REFERENCE)
C.freshSargassumKgPerDay   = 1500;  % PYRO_CELL.md, balance de materia
C.initialMoisture          = 0.82;  % Cheatham et al. 2026, DOI 10.3390/pr14152403 (NO 80 %)
C.targetMoistureStage1     = 0.60;  % salida de centrifugado (decision propia)
C.targetMoistureStage2     = 0.20;  % salida de invernadero (decision propia)

%% Energia (ENERGY_CONSTANTS)
% Milledge et al. 2015, DOI 10.5539/enrr.v5n1p28 (medido a 400 C)
C.pyrolysisHeatPerKgDry400C   = 0.5;   % MJ/kg, desde 20 C, sin precalentar
C.syngasBiocrudeYield         = 2.9;   % MJ/kg seco, energia de syngas + biocrudo a 400 C
C.evaporationEnergyPerKgWater = 2.6;   % MJ/kg agua, teorico, antes de eficiencia
C.sargassumSpecificHeat       = 1.3;   % kJ/(kg K), Milledge et al. 2015
C.ambientTempC                = 20;    % Tamb del calculo original de Milledge
% Patentes USPTO de deshidratacion de biomasa/lodos
C.centrifugeEnergyPerKgWater  = 0.2;   % MJ/kg agua
% Decision propia: el invernadero no captura el 100 % de la energia teorica
C.greenhouseEfficiency        = 0.5;
% Diseno propio
C.preheatedTempC              = 40;    % entrada al reactor (precalentado en Etapa 2)
C.reactorDesignTempC          = 500;   % punto de diseno dentro de 400-600 C

%% Poder calorifico derivado (HHV_DERIVED)
% Despejados de Milledge et al. 2015 a 400 C: (MJ por kg de sargazo) / (rendimiento masico)
C.biocharHHV = 10.6 / 0.676;   % = 15.68 MJ/kg de biochar
C.biooilHHV  = 2.6  / 0.113;   % = 23.0  MJ/kg de bio-oil
C.syngasHHV  = 0.3  / 0.165;   % = 1.82  MJ/kg de SYNGAS (no de masa seca total)
C.syngasMassYield = 0.165;     % kg syngas / kg seco. Aplicar ANTES de usar syngasHHV.

%% Rendimiento de biochar: los dos unicos puntos medidos
C.biocharYield400C = 0.676;    % Milledge et al. 2015
C.biocharYield600C = 0.6445;   % Cheatham et al. 2026 (51.91 % es el valor a 800 C)

%% Sitio y equipo de Etapa 2 (constantes privadas de constants.ts)
C.greenhouseAreaM2            = 35;
C.solarIrradianceKWhM2Day     = 5.5;  % Quintana Roo, franja costera
C.thermalCollectorUtilization = 0.6;  % decision propia

%% Estacionalidad (SEASONALITY_CONSTANTS)
C.bufferTargetDays        = 49;
C.bufferTargetKg          = 16537.5;
C.bufferStorageM3         = 82.7;
C.bufferMoistureTargetPct = 10;      % base seca, umbral de estabilidad
end
