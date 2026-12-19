%% SARGAZO: balance de masa y energia de la corriente 01 (sargazo -> biochar)
% RECONSTRUCCION (dic. 2026): el script original sargazo.m no se publico en este
% repositorio. Esta version reproduce las formulas del primer modelo web (torre de
% 1,500 kg/dia). La planta actual se calcula en pyrocell/. Las constantes vienen
% de constantes.m.
%
% Ejecutar en MATLAB u Octave:  sargazo

clear; clc;
C = constantes();

%% 1. BALANCE DE MASA
% m_agua = m_seca * (Hi/(1-Hi) - Hf/(1-Hf)), forma general del balance de materia
fresh_kg   = C.freshSargassumKgPerDay;
dry_kg     = fresh_kg * (1 - C.initialMoisture);
out1_kg    = dry_kg / (1 - C.targetMoistureStage1);   % salida de centrifugado
water1_kg  = fresh_kg - out1_kg;
out2_kg    = dry_kg / (1 - C.targetMoistureStage2);   % salida de invernadero
water2_kg  = out1_kg - out2_kg;

fprintf('=== BALANCE DE MASA (por dia) ===\n');
fprintf('Sargazo fresco:            %8.1f kg (humedad %.0f %%)\n', fresh_kg, 100*C.initialMoisture);
fprintf('Materia seca:              %8.1f kg\n', dry_kg);
fprintf('Etapa 1, salida (%.0f %%):   %8.1f kg | agua retirada %8.1f kg\n', 100*C.targetMoistureStage1, out1_kg, water1_kg);
fprintf('Etapa 2, salida (%.0f %%):   %8.1f kg | agua retirada %8.1f kg\n', 100*C.targetMoistureStage2, out2_kg, water2_kg);

%% 2. BALANCE DE ENERGIA, ETAPAS 1 Y 2
E1_MJ        = water1_kg * C.centrifugeEnergyPerKgWater;
E2_theo_MJ   = water2_kg * C.evaporationEnergyPerKgWater;
E2_req_MJ    = E2_theo_MJ / C.greenhouseEfficiency;
E2_req_kWh   = E2_req_MJ / 3.6;
gh_kWh       = C.greenhouseAreaM2 * C.solarIrradianceKWhM2Day;
deficit_kWh  = max(0, E2_req_kWh - gh_kWh);
collector_m2 = deficit_kWh / (C.solarIrradianceKWhM2Day * C.thermalCollectorUtilization);

fprintf('\n=== ENERGIA, ETAPAS 1-2 (por dia) ===\n');
fprintf('Etapa 1 (centrifugado):    %8.1f MJ (%.1f kWh)\n', E1_MJ, E1_MJ/3.6);
fprintf('Etapa 2 teorica:           %8.1f MJ\n', E2_theo_MJ);
fprintf('Etapa 2 requerida (ef %.0f %%): %6.1f MJ = %.1f kWh\n', 100*C.greenhouseEfficiency, E2_req_MJ, E2_req_kWh);
fprintf('Invernadero pasivo:        %8.1f kWh (%d m2 x %.1f kWh/m2/dia)\n', gh_kWh, C.greenhouseAreaM2, C.solarIrradianceKWhM2Day);
fprintf('Deficit Etapa 2:           %8.1f kWh -> colectores termicos %.1f m2\n', deficit_kWh, collector_m2);

%% 3. PIROLISIS (Etapa 3) A LA TEMPERATURA DE DISENO
T  = C.reactorDesignTempC;
q_pyro      = C.sargassumSpecificHeat * (T - C.preheatedTempC) / 1000;   % MJ/kg seco
surplus_kg  = C.syngasBiocrudeYield - q_pyro;                          % MJ/kg seco
surplus_tot = surplus_kg * dry_kg;                                     % MJ/dia
Y_biochar   = C.biocharYield400C + (C.biocharYield600C - C.biocharYield400C) / (600 - 400) * (T - 400);
biochar_kg  = Y_biochar * dry_kg;

% Comprobacion de unidades del syngas: el HHV es por kg de SYNGAS, no por kg seco.
% El error historico (~6x) fue multiplicar syngasHHV por dry_kg sin el rendimiento masico.
syngas_MJ_ok  = C.syngasHHV * C.syngasMassYield * dry_kg;
syngas_MJ_bad = C.syngasHHV * dry_kg;

fprintf('\n=== PIROLISIS a %d C ===\n', T);
fprintf('Calor de pirolisis:        %8.3f MJ/kg seco (desde %d C precalentado)\n', q_pyro, C.preheatedTempC);
fprintf('Excedente energetico:      %8.3f MJ/kg seco -> %.1f MJ/dia\n', surplus_kg, surplus_tot);
if surplus_kg >= 0, estado = 'EXCEDENTE'; else, estado = 'DEFICIT'; end
fprintf('Estado del balance:        %s\n', estado);
fprintf('Rendimiento de biochar:    %8.1f %% (interpolado, estimacion propia) -> %.1f kg/dia\n', 100*Y_biochar, biochar_kg);
fprintf('Syngas (con rendimiento):  %8.1f MJ/dia | sin rendimiento seria %.1f MJ/dia (%.1fx)\n', ...
    syngas_MJ_ok, syngas_MJ_bad, syngas_MJ_bad / syngas_MJ_ok);
