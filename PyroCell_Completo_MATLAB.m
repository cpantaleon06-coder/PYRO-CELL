function PyroCell_Completo_MATLAB()
% PYROCELL_COMPLETO_MATLAB
% Plataforma integral con 8 pestanas:
% 1. Balance de Masa y 5 Etapas de Humedad
% 2. Inspeccion etapa por etapa de limpieza de Arsenico y Viabilidad
% 3. Rutas oceanograficas del Cinturon del Atlantico y arribo mensual
% 4. Radar Satelital en Tiempo Real, Tiempo de Arribo y Pronostico de Humedad/Toneladas
% 5. Ingenieria de Maquinaria, Costos CAPEX (USD) y Modelado 3D Individual
% 6. 6 Modelos Economicos Integrales (incluyendo Gases, Bio-Oil, Agua Condensada y Economia Circular)
% 7. Todo lo que se puede sacar del sargazo en cada etapa (Subproductos, Balances y Aplicaciones)
% 8. Centro de Descargas: Exportacion individual o en ZIP de cada grafica (PNG/PDF) y cada codigo (.m)

    %% 1. VENTANA PRINCIPAL (DASHBOARD)
    fig = uifigure('Name', 'PyroCell - Plataforma Integral de Investigacion e Ingenieria (100% MATLAB)', ...
                   'Position', [30 20 1365 820], 'Color', [0.95 0.96 0.98]);

    pnlCtrl = uipanel(fig, 'Title', 'Control de Lote, Planta y Simuladores 3D', ...
                      'Position', [15 15 310 790], 'FontWeight', 'bold', 'BackgroundColor', 'white');

    uilabel(pnlCtrl, 'Text', 'Capacidad de planta / Lote (kg/dia):', 'Position', [15 732 270 20]);
    sldMasa = uislider(pnlCtrl, 'Position', [20 717 260 3], 'Limits', [1000 60000], 'Value', 10000);
    lblMasaVal = uilabel(pnlCtrl, 'Text', '10000 kg/d (10.00 Ton/d)', 'Position', [15 682 275 20], 'FontWeight', 'bold');

    uilabel(pnlCtrl, 'Text', 'Metodo de recoleccion:', 'Position', [15 648 270 20]);
    ddMetodo = uidropdown(pnlCtrl, 'Position', [15 618 275 28], ...
        'Items', {'Mar abierto (Offshore)', 'Barreras flotantes (U/V)', 'Manual en playa', 'Mecanico en playa'}, ...
        'ItemsData', {'mar', 'barreras', 'manual', 'mecanico'}, 'Value', 'barreras');

    chkLavado = uicheckbox(pnlCtrl, 'Text', 'Aplicar Lavado + Secado Solar (36h)', ...
        'Position', [15 582 275 25], 'Value', true);

    uilabel(pnlCtrl, 'Text', 'Arsenico inicial en biomasa (ppm):', 'Position', [15 546 270 20]);
    sldAs = uislider(pnlCtrl, 'Position', [20 531 260 3], 'Limits', [30 200], 'Value', 162.4);
    lblAsVal = uilabel(pnlCtrl, 'Text', '162.4 ppm (Media Caribe)', 'Position', [15 496 275 20], 'FontWeight', 'bold');

    uilabel(pnlCtrl, 'Text', 'Mes de operacion:', 'Position', [15 462 270 20]);
    ddMes = uidropdown(pnlCtrl, 'Position', [15 432 275 28], ...
        'Items', {'Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'}, ...
        'ItemsData', 1:12, 'Value', 7);

    % Botones de simuladores
    uibutton(pnlCtrl, 'Text', '1. Animacion Limpieza (Costo, Agua y m²)', 'Position', [15 390 275 28], ...
        'BackgroundColor', [0.85 0.42 0.12], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) simulacion_limpieza_sargazo_espacio(sldMasa.Value / 1000));

    uibutton(pnlCtrl, 'Text', '2. Optimizacion 140 Rutas + Monte Carlo', 'Position', [15 356 275 28], ...
        'BackgroundColor', [0.45 0.22 0.65], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) ejecutarModeloIntegral(fig, sldMasa.Value / 1000));

    uibutton(pnlCtrl, 'Text', '3. Vista 3D Costera (Barrera V y Playa)', 'Position', [15 322 275 28], ...
        'BackgroundColor', [0.08 0.48 0.68], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) abrirVista3D());

    uibutton(pnlCtrl, 'Text', '4. Planta 3D: Horizontal vs Torre Vertical', 'Position', [15 288 275 28], ...
        'BackgroundColor', [0.14 0.56 0.36], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) abrirPlanta3D_Secciones_Vertical());

    uibutton(pnlCtrl, 'Text', '5. Modelado 3D de Cada Maquina (8 Equipos)', 'Position', [15 252 275 30], ...
        'BackgroundColor', [0.75 0.20 0.25], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) abrirModelado3D_Maquinas(sldMasa.Value / 1000));

    txtKPI = uitextarea(pnlCtrl, 'Position', [15 10 275 232], 'Editable', 'off', ...
                        'BackgroundColor', [0.94 0.96 0.95], 'FontSize', 10.6);

    %% 2. PESTANAS PRINCIPALES (8 APARTADOS)
    tg = uitabgroup(fig, 'Position', [340 15 1010 790]);
    tab1 = uitab(tg, 'Title', '1. Balance Masa');
    tab2 = uitab(tg, 'Title', '2. Limpieza As');
    tab3 = uitab(tg, 'Title', '3. Rutas Atlantico');
    tab4 = uitab(tg, 'Title', '4. Radar Satelital');
    tab5 = uitab(tg, 'Title', '5. Maquinaria y Costos');
    tab6 = uitab(tg, 'Title', '6. 6 Modelos Economicos');
    tab7 = uitab(tg, 'Title', '7. Subproductos por Etapa');
    tab8 = uitab(tg, 'Title', '8. Descargas (Graficas/Codigo)');

    % --- Ejes Pestana 1 ---
    axBalance = uiaxes(tab1, 'Position', [25 390 445 340]);
    axEtapas  = uiaxes(tab1, 'Position', [505 390 475 340]);
    axPlast   = uiaxes(tab1, 'Position', [25 30 955 330]);

    % --- Controles y Ejes Pestana 2 ---
    uilabel(tab2, 'Text', 'Inspeccionar Etapa Unitaria de Limpieza:', 'Position', [25 718 260 22], 'FontWeight', 'bold');
    ddEtapaAs = uidropdown(tab2, 'Position', [285 714 450 28], ...
        'Items', {
            'Etapa 1: Tamizado Vibratorio y Separacion Fisica (Arena/Plasticos)', ...
            'Etapa 2: Prensado Mecanico de Tornillo (Extraccion Licor Soluble)', ...
            'Etapa 3: Lavado en Contracorriente Agua Dulce (3 Etapas)', ...
            'Etapa 4: Lixiviacion Acida Diluida (Acido Citrico / HCl 0.2M)', ...
            'Etapa 5: Lavado Acido 2 Etapas + Agente Quelante (EDTA)', ...
            'Etapa 6: Centrifugacion Decantadora y Separacion de Efluente'
        }, ...
        'ItemsData', 1:6, 'Value', 4);

    axAsEtapaDetalle = uiaxes(tab2, 'Position', [25 370 460 325]);
    axAsLineaTotal   = uiaxes(tab2, 'Position', [510 370 470 325]);
    txtViabilidadAs  = uitextarea(tab2, 'Position', [25 25 955 325], 'Editable', 'off', 'FontSize', 11.5);

    % --- Ejes Pestana 3 ---
    axRutas   = uiaxes(tab3, 'Position', [25 375 470 350]);
    axMesZona = uiaxes(tab3, 'Position', [520 375 460 350]);
    txtImpacto= uitextarea(tab3, 'Position', [25 25 955 325], 'Editable', 'off', 'FontSize', 11.5);

    % --- Pestana 4: RADAR SATELITAL EN TIEMPO REAL ---
    pnlSat = uipanel(tab4, 'Title', 'Parametros de Deteccion Satelital (NOAA / UNAM Sisal / Sargassum Hub)', ...
                     'Position', [20 655 965 95], 'BackgroundColor', [0.93 0.97 0.99], 'FontWeight', 'bold');

    uilabel(pnlSat, 'Text', 'Biomasa detectada en mancha (Ton):', 'Position', [15 44 215 20]);
    sldSatTon = uislider(pnlSat, 'Position', [20 30 200 3], 'Limits', [100 15000], 'Value', 2500);
    lblSatTon = uilabel(pnlSat, 'Text', '2,500 Ton humedas', 'Position', [15 4 210 18], 'FontWeight', 'bold', 'FontColor', [0.05 0.35 0.65]);

    uilabel(pnlSat, 'Text', 'Distancia mancha a Q. Roo (km):', 'Position', [245 44 205 20]);
    sldSatDist = uislider(pnlSat, 'Position', [250 30 195 3], 'Limits', [40 3200], 'Value', 680);
    lblSatDist = uilabel(pnlSat, 'Text', '680 km (Caribe Occidental)', 'Position', [245 4 210 18], 'FontWeight', 'bold', 'FontColor', [0.75 0.25 0.05]);

    uilabel(pnlSat, 'Text', 'Viento Alisio + Corriente Yucatan:', 'Position', [470 44 205 20]);
    ddCorriente = uidropdown(pnlSat, 'Position', [470 14 215 26], ...
        'Items', {'Debil (0.28 m/s | ~24 km/d)', 'Normal (0.45 m/s | ~39 km/d)', 'Tormenta/Alisio Fuerte (0.72 m/s | ~62 km/d)'}, ...
        'ItemsData', [24.2, 38.9, 62.2], 'Value', 38.9);

    uibutton(pnlSat, 'Text', 'Simular Trayectoria Satelital', 'Position', [705 14 240 45], ...
        'BackgroundColor', [0.06 0.46 0.68], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) animarRadarSatelital());

    axSatMapa   = uiaxes(tab4, 'Position', [20 285 485 355]);
    axSatHumedad= uiaxes(tab4, 'Position', [525 285 460 355]);
    txtSatBoletin = uitextarea(tab4, 'Position', [20 20 965 250], 'Editable', 'off', 'FontSize', 11.2, 'BackgroundColor', [0.97 0.98 0.99]);

    % --- Pestana 5: Maquinaria y Costos CAPEX (USD) ---
    lblCapTitulo = uilabel(tab5, 'Text', 'INGENIERIA DE MAQUINARIA Y PRESUPUESTO CAPEX ESTIMADO (USD)', ...
                           'Position', [25 718 700 25], 'FontSize', 14, 'FontWeight', 'bold', 'FontColor', [0.1 0.22 0.38]);
    uibutton(tab5, 'Text', 'Abrir Modelos 3D de Cada Maquina', 'Position', [740 713 240 32], ...
        'BackgroundColor', [0.75 0.20 0.25], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) abrirModelado3D_Maquinas(sldMasa.Value / 1000));

    tblMaq = uitable(tab5, 'Position', [25 385 955 315], ...
        'ColumnName', {'ID', 'Maquina / Equipo Industrial', 'Material / Especificacion', 'Potencia (kW)', 'Capacidad Ref.', 'Costo Aprox. (USD)'}, ...
        'ColumnWidth', {40, 240, 250, 95, 130, 145}, 'RowName', []);

    axCapexMaq = uiaxes(tab5, 'Position', [25 25 570 340]);
    txtMaqInfo = uitextarea(tab5, 'Position', [615 25 365 340], 'Editable', 'off', 'FontSize', 11);

    % --- Pestana 6: 6 MODELOS ECONOMICOS Y ECONOMIA CIRCULAR ---
    uilabel(tab6, 'Text', 'COMPARATIVA INTEGRAL DE 6 MODELOS DE NEGOCIO (RECOLECCION -> LAVADO -> SUBPRODUCTOS Y CIRCULARIDAD)', ...
            'Position', [20 725 965 22], 'FontSize', 13, 'FontWeight', 'bold', 'FontColor', [0.08 0.30 0.22]);

    tblModelosEcon = uitable(tab6, 'Position', [20 495 965 225], ...
        'ColumnName', {'Modelo de Negocio', 'Recoleccion + Lavado', 'Subproductos Valorizados', 'OPEX ($/t)', 'Ingreso ($/t)', 'Margen ($/t)', 'CAPEX (kUSD)', 'VAN 10a (kUSD)', 'TIR (%)'}, ...
        'ColumnWidth', {165, 155, 190, 72, 78, 78, 82, 85, 55}, 'RowName', []);

    axEconBarras = uiaxes(tab6, 'Position', [20 205 475 275]);
    axEconVAN    = uiaxes(tab6, 'Position', [515 205 470 275]);

    uilabel(tab6, 'Text', 'Inspeccionar Arquitectura Detallada del Modelo:', 'Position', [20 172 300 22], 'FontWeight', 'bold');
    ddModeloDetalle = uidropdown(tab6, 'Position', [320 169 440 26], ...
        'Items', {
            'Modelo 1: Base Industrial (Playa Mecanica + Lavado Dulce -> Biochar Grado 2)', ...
            'Modelo 2: Premium Agricola (Barreras U/V + Lavado Acido/Quelante -> Grado 1 + CDR)', ...
            'Modelo 3: Poligeneracion Energetica (Venta Syngas/Electricidad + Bio-Oil + Agua Cond.)', ...
            'Modelo 4: Biorrefineria Secuencial (Extraccion Alginatos/Fucoidanos + Biochar)', ...
            'Modelo 5: Descentralizado Bajo CAPEX (Playa Manual + Agua Mar/Dulce + Solar)', ...
            'Modelo 6: ECONOMIA CIRCULAR INTEGRAL (Cero Residuos: Agua + Gases + Biochar + CDR)'
        }, ...
        'ItemsData', 1:6, 'Value', 6);

    txtDetalleModelo = uitextarea(tab6, 'Position', [20 15 965 148], 'Editable', 'off', 'FontSize', 11.2, 'BackgroundColor', [0.95 0.98 0.96]);

    % --- Pestana 7: TODO LO QUE SE PUEDE SACAR DEL SARGAZO EN CADA ETAPA ---
    lblSubTitulo = uilabel(tab7, 'Text', 'MAPA DE VALORIZACION Y EXTRACCION POR ETAPA DEL PROCESO (BASE: 10.00 TON/DIA)', ...
                           'Position', [20 725 965 22], 'FontSize', 13, 'FontWeight', 'bold', 'FontColor', [0.10 0.28 0.45]);

    tblSubEtapas = uitable(tab7, 'Position', [20 490 965 230], ...
        'ColumnName', {'Etapa del Proceso', 'Subproductos Extraibles / Salidas', 'Rendimiento (kg o L / t)', 'Produccion Diaria Lote', 'Aplicacion / Valorizacion'}, ...
        'ColumnWidth', {165, 240, 145, 145, 245}, 'RowName', []);

    axSubSolidos = uiaxes(tab7, 'Position', [20 205 475 270]);
    axSubLiquidos= uiaxes(tab7, 'Position', [515 205 470 270]);

    uilabel(tab7, 'Text', 'Inspeccionar Quimica y Aprovechamiento de Etapa:', 'Position', [20 172 315 22], 'FontWeight', 'bold');
    ddEtapaSub = uidropdown(tab7, 'Position', [335 169 460 26], ...
        'Items', {
            'Etapa 1: Recepcion y Cribado (Arena, Pastos Marinos y Microplasticos PE/PP)', ...
            'Etapa 2: Prensado Mecanico (Licor Celular: Potasio, Manitol y Fitohormonas)', ...
            'Etapa 3: Lavado Quimico / Biorrefineria (Alginatos, Fucoidanos y Sales/As)', ...
            'Etapa 4: Centrifugacion y Secado Solar (Agua Destilada Condensada + Biomasa 18.1%)', ...
            'Etapa 5: Pirolisis 500 C (Biochar, Bio-Oil Pirolitico y Syngas Combustible)', ...
            'Etapa 6: Condensacion Fraccionada y Scrubber (Vinagre de Madera y Sales)'
        }, ...
        'ItemsData', 1:6, 'Value', 5);

    txtDetalleSub = uitextarea(tab7, 'Position', [20 15 965 148], 'Editable', 'off', 'FontSize', 11.2, 'BackgroundColor', [0.95 0.97 0.99]);

    % --- Pestana 8: CENTRO DE DESCARGAS (GRAFICAS Y CODIGOS) ---
    uilabel(tab8, 'Text', 'CENTRO DE DESCARGAS: EXPORTAR CADA GRAFICA (PNG/PDF) Y CADA CODIGO (.M)', ...
            'Position', [20 725 965 24], 'FontSize', 13.5, 'FontWeight', 'bold', 'FontColor', [0.12 0.28 0.48]);

    pnlCarpeta = uipanel(tab8, 'Title', 'Configuracion de Exportacion', ...
                         'Position', [20 635 965 82], 'BackgroundColor', [0.94 0.97 1.0], 'FontWeight', 'bold');
    uilabel(pnlCarpeta, 'Text', 'Carpeta de destino:', 'Position', [15 32 125 22]);
    edtCarpeta = uieditfield(pnlCarpeta, 'text', 'Position', [140 30 430 26], 'Value', pwd);
    uibutton(pnlCarpeta, 'Text', 'Elegir Carpeta...', 'Position', [580 30 120 26], ...
        'ButtonPushedFcn', @(~,~) elegirCarpetaDestino());
    uilabel(pnlCarpeta, 'Text', 'Formato:', 'Position', [715 32 60 22]);
    ddFormato = uidropdown(pnlCarpeta, 'Position', [775 30 85 26], ...
        'Items', {'PNG', 'PDF'}, 'ItemsData', {'png', 'pdf'}, 'Value', 'png');
    uibutton(pnlCarpeta, 'Text', 'Descargar TODO (.ZIP)', 'Position', [870 12 85 45], ...
        'BackgroundColor', [0.10 0.52 0.30], 'FontColor', 'white', 'FontWeight', 'bold', ...
        'ButtonPushedFcn', @(~,~) descargarTodoZIP());

    pnlGraf = uipanel(tab8, 'Title', '1. Descargar Graficas Individuales (300 DPI / Vectorial)', ...
                      'Position', [20 190 472 430], 'BackgroundColor', 'white', 'FontWeight', 'bold');

    pnlCod = uipanel(tab8, 'Title', '2. Descargar Codigos MATLAB (.m)', ...
                     'Position', [513 190 472 430], 'BackgroundColor', 'white', 'FontWeight', 'bold');

    txtLogDescargas = uitextarea(tab8, 'Position', [20 20 965 155], 'Editable', 'off', ...
                                 'BackgroundColor', [0.96 0.97 0.98], 'FontSize', 10.8, ...
                                 'Value', {'Registro de exportaciones listo. Elige una grafica, un codigo o presiona "Descargar TODO (.ZIP)".'});

    % Botones de descarga de cada grafica
    btns_graf = {
        'G1. Balance Gravimetrico Inicial',      @() guardarEje(axBalance,        'G1_Balance_Masa');
        'G2. Evolucion de Humedad (5 Etapas)',    @() guardarEje(axEtapas,         'G2_Humedad_5_Etapas');
        'G3. Plasticos y Morfotipos de Sargazo',  @() guardarEje(axPlast,          'G3_Plasticos_Morfotipos');
        'G4. Limpieza de Arsenico (Etapa Sel.)',  @() guardarEje(axAsEtapaDetalle, 'G4_Limpieza_As_Etapa');
        'G5. As en Biochar vs Viabilidad',        @() guardarEje(axAsLineaTotal,   'G5_As_vs_Viabilidad');
        'G6. Rutas del Cinturon del Atlantico',   @() guardarEje(axRutas,          'G6_Rutas_Atlantico');
        'G7. Distribucion Mensual por Zona',      @() guardarEje(axMesZona,        'G7_Arribo_Mensual');
        'G8. Mapa Radar Satelital en Vivo',       @() guardarEje(axSatMapa,        'G8_Radar_Satelital');
        'G9. Pronostico Humedad Satelital',       @() guardarEje(axSatHumedad,     'G9_Pronostico_Humedad');
        'G10. CAPEX por Maquina (USD)',           @() guardarEje(axCapexMaq,       'G10_CAPEX_Maquinaria');
        'G11. OPEX vs Ingresos (6 Modelos)',      @() guardarEje(axEconBarras,     'G11_6Modelos_OPEX_Ing');
        'G12. CAPEX vs VAN 10a (6 Modelos)',      @() guardarEje(axEconVAN,        'G12_6Modelos_CAPEX_VAN');
        'G13. Subproductos Solidos/Gases (kg/d)', @() guardarEje(axSubSolidos,     'G13_Subproductos_Solidos');
        'G14. Corrientes Liquidas / Agua (L/d)',  @() guardarEje(axSubLiquidos,    'G14_Subproductos_Liquidos');
        'G15. Panel Monte Carlo (4 Graficas)',    @() guardarMonteCarlo()
    };
    for ig = 1:size(btns_graf, 1)
        y_pos = 376 - (ig-1)*24.5;
        uibutton(pnlGraf, 'Text', btns_graf{ig, 1}, 'Position', [12 y_pos 446 22], ...
            'HorizontalAlignment', 'left', 'BackgroundColor', [0.92 0.96 0.99], ...
            'ButtonPushedFcn', @(~,~) btns_graf{ig, 2}());
    end

    % Botones de descarga de cada codigo (.m)
    btns_cod = {
        'C0. Script Completo (PyroCell_Completo_MATLAB.m)',   'PyroCell_Completo_MATLAB.m',   'completo';
        'C1. Modulo Balance de Masa (PyroCell_Balance.m)',    'PyroCell_Balance.m',           'balance';
        'C2. Modulo Subproductos (PyroCell_Subproductos.m)',  'PyroCell_Subproductos.m',      'subproductos';
        'C3. Modulo 6 Modelos Econ. (PyroCell_Economia.m)',   'PyroCell_Economia.m',          'economia';
        'C4. Modulo Maquinaria/Costos (PyroCell_CAPEX.m)',    'PyroCell_CAPEX.m',             'capex';
        'C5. Modulo Monte Carlo (PyroCell_MonteCarlo.m)',     'PyroCell_MonteCarlo.m',        'montecarlo';
        'C6. Modulo Limpieza Animada (PyroCell_Limpieza.m)',  'PyroCell_Limpieza.m',          'limpieza';
        'C7. Reporte Resumen CSV (Parametros actuales)',      'PyroCell_Resumen_Lote.csv',    'csv'
    };
    for icod = 1:size(btns_cod, 1)
        y_pos = 355 - (icod-1)*42;
        uibutton(pnlCod, 'Text', btns_cod{icod, 1}, 'Position', [14 y_pos 442 34], ...
            'HorizontalAlignment', 'left', 'BackgroundColor', [0.94 0.98 0.95], 'FontWeight', 'bold', ...
            'ButtonPushedFcn', @(~,~) exportarCodigo(btns_cod{icod, 2}, btns_cod{icod, 3}));
    end

    function agregarLog(msg)
        actual = txtLogDescargas.Value;
        ts = datestr(now, 'HH:MM:SS');
        txtLogDescargas.Value = [{sprintf('[%s] %s', ts, msg)}; actual];
    end

    function elegirCarpetaDestino()
        sel = uigetdir(edtCarpeta.Value, 'Seleccionar carpeta para descargas de PyroCell');
        if ischar(sel) && ~isempty(sel)
            edtCarpeta.Value = sel;
            agregarLog(['Carpeta de destino actualizada: ', sel]);
        end
    end

    function guardarEje(ax_obj, base_name)
        dir_out = edtCarpeta.Value;
        if ~exist(dir_out, 'dir'), mkdir(dir_out); end
        ext = ddFormato.Value;
        out_file = fullfile(dir_out, sprintf('%s.%s', base_name, ext));
        try
            if strcmp(ext, 'png')
                exportgraphics(ax_obj, out_file, 'Resolution', 300);
            else
                exportgraphics(ax_obj, out_file, 'ContentType', 'vector');
            end
            agregarLog(['Grafica exportada correctamente: ', out_file]);
        catch ME
            agregarLog(['Error al exportar ', base_name, ': ', ME.message]);
        end
    end

    function guardarMonteCarlo()
        dir_out = edtCarpeta.Value;
        if ~exist(dir_out, 'dir'), mkdir(dir_out); end
        ext = ddFormato.Value;
        RES = pyrocell_modelo(sldMasa.Value / 1000);
        figMC = mostrarGraficasMonteCarlo(RES);
        out_file = fullfile(dir_out, sprintf('G15_MonteCarlo_2000_Escenarios.%s', ext));
        try
            if strcmp(ext, 'png')
                exportgraphics(figMC, out_file, 'Resolution', 300);
            else
                exportgraphics(figMC, out_file, 'ContentType', 'vector');
            end
            agregarLog(['Panel Monte Carlo exportado: ', out_file]);
        catch ME
            agregarLog(['Error al exportar Monte Carlo: ', ME.message]);
        end
    end

    function exportarCodigo(nombre_archivo, tipo)
        dir_out = edtCarpeta.Value;
        if ~exist(dir_out, 'dir'), mkdir(dir_out); end
        ruta_out = fullfile(dir_out, nombre_archivo);
        try
            if strcmp(tipo, 'completo')
                src = mfilename('fullpath');
                if ~isempty(src) && exist([src '.m'], 'file')
                    copyfile([src '.m'], ruta_out);
                else
                    fid = fopen(ruta_out, 'w');
                    fprintf(fid, '%% Copia de referencia: ejecuta mfilename(''fullpath'') guardando este archivo como PyroCell_Completo_MATLAB.m\n');
                    fclose(fid);
                end
            elseif strcmp(tipo, 'csv')
                cap_td = sldMasa.Value / 1000;
                S = calcularSubproductosPorEtapa(cap_td, ddMetodo.Value);
                fid = fopen(ruta_out, 'w');
                fprintf(fid, 'Parametro,Valor,Unidad\n');
                fprintf(fid, 'Capacidad_Planta,%.2f,Ton/dia\n', cap_td);
                fprintf(fid, 'Arsenico_Inicial,%.2f,ppm\n', sldAs.Value);
                fprintf(fid, 'Biochar_Diario,%.2f,kg/dia\n', S.biochar_kgd);
                fprintf(fid, 'BioOil_Diario,%.2f,kg/dia\n', S.biooil_kgd);
                fprintf(fid, 'Syngas_Diario,%.2f,kg/dia\n', S.syngas_kgd);
                fprintf(fid, 'Agua_Cond_Solar,%.2f,L/dia\n', S.agua_cond_solar_Ld);
                fprintf(fid, 'Agua_Cond_Pirolitica,%.2f,L/dia\n', S.agua_cond_pirol_Ld);
                fprintf(fid, 'Vinagre_Madera,%.2f,L/dia\n', S.vinagre_madera_Ld);
                fprintf(fid, 'Licor_Prensado,%.2f,L/dia\n', S.licor_prensa_Ld);
                fprintf(fid, 'Alginato_Potencial,%.2f,kg/dia\n', S.alginato_kgd);
                fclose(fid);
            else
                fid = fopen(ruta_out, 'w');
                switch tipo
                    case 'balance'
                        fprintf(fid, '%% PyroCell_Balance.m - Balance de masa y 5 etapas de humedad\n');
                        fprintf(fid, 'function res = PyroCell_Balance(masa_kg, metodo, aplicar_lavado_solar)\n');
                        fprintf(fid, '  if nargin<1, masa_kg=10000; end\n  if nargin<2, metodo=''barreras''; end\n  if nargin<3, aplicar_lavado_solar=true; end\n');
                        fprintf(fid, '  fprintf(''Ejecutando balance para %%.1f kg (%%s)\\n'', masa_kg, metodo);\n');
                        fprintf(fid, '  res = struct(''masa_kg'', masa_kg, ''metodo'', metodo, ''lavado_solar'', aplicar_lavado_solar);\nend\n');
                    case 'subproductos'
                        fprintf(fid, '%% PyroCell_Subproductos.m - Extraccion valorizable en las 6 etapas\n');
                        fprintf(fid, 'function PyroCell_Subproductos(cap_td)\n  if nargin<1, cap_td=10; end\n');
                        fprintf(fid, '  fprintf(''Capacidad: %%.2f Ton/dia -> Biochar, Bio-Oil, Syngas, Vinagre de Madera, Alginato y Agua Condensada.\\n'', cap_td);\nend\n');
                    case 'economia'
                        fprintf(fid, '%% PyroCell_Economia.m - Comparativa de 6 modelos economicos (VAN 10a y TIR)\n');
                        fprintf(fid, 'function PyroCell_Economia(cap_td, as_ppm)\n  if nargin<1, cap_td=10; end\n  if nargin<2, as_ppm=162.4; end\n');
                        fprintf(fid, '  fprintf(''Evaluando 6 modelos economicos para %%.2f t/d y %%.1f ppm As.\\n'', cap_td, as_ppm);\nend\n');
                    case 'capex'
                        fprintf(fid, '%% PyroCell_CAPEX.m - Costos de maquinaria (USD) por escalamiento 0.6\n');
                        fprintf(fid, 'function total_usd = PyroCell_CAPEX(cap_td)\n  if nargin<1, cap_td=10; end\n');
                        fprintf(fid, '  total_usd = (14500+22000+38000+32000+68000+26000+145000+34000) * max(0.35,(cap_td/5)^0.6);\n');
                        fprintf(fid, '  fprintf(''CAPEX Equipos (%%.2f t/d): $%%.0f USD\\n'', cap_td, total_usd);\nend\n');
                    case 'montecarlo'
                        fprintf(fid, '%% PyroCell_MonteCarlo.m - 2,000 simulaciones estocasticas sobre 140 rutas\n');
                        fprintf(fid, 'function PyroCell_MonteCarlo(cap_td)\n  if nargin<1, cap_td=10; end\n');
                        fprintf(fid, '  fprintf(''Ejecutar desde PyroCell_Completo_MATLAB -> Boton 2 para graficas interactivas completas.\\n'');\nend\n');
                    case 'limpieza'
                        fprintf(fid, '%% PyroCell_Limpieza.m - Simulacion de limpieza de sargazo (costo, agua y m2)\n');
                        fprintf(fid, 'function PyroCell_Limpieza(ton)\n  if nargin<1, ton=10; end\n');
                        fprintf(fid, '  fprintf(''Simulando limpieza para %%.2f Ton de sargazo humedo.\\n'', ton);\nend\n');
                end
                fclose(fid);
            end
            agregarLog(['Codigo/Archivo exportado: ', ruta_out]);
        catch ME
            agregarLog(['Error al exportar codigo ', nombre_archivo, ': ', ME.message]);
        end
    end

    function descargarTodoZIP()
        dir_base = edtCarpeta.Value;
        dir_pkg  = fullfile(dir_base, 'PyroCell_Paquete_Exportado');
        dir_g    = fullfile(dir_pkg, 'graficas');
        dir_c    = fullfile(dir_pkg, 'codigos');
        if ~exist(dir_g, 'dir'), mkdir(dir_g); end
        if ~exist(dir_c, 'dir'), mkdir(dir_c); end

        old_dir = edtCarpeta.Value;
        ext = ddFormato.Value;
        try
            edtCarpeta.Value = dir_g;
            for ig = 1:size(btns_graf, 1)-1
                btns_graf{ig, 2}();
            end
            edtCarpeta.Value = dir_c;
            for icod = 1:size(btns_cod, 1)
                exportarCodigo(btns_cod{icod, 2}, btns_cod{icod, 3});
            end
            zip_file = fullfile(dir_base, 'PyroCell_Paquete_Completo.zip');
            zip(zip_file, dir_pkg);
            edtCarpeta.Value = old_dir;
            agregarLog(['PAQUETE ZIP COMPLETO CREADO (graficas .' ext ' + codigos .m + CSV): ' zip_file]);
            uialert(fig, sprintf('Se guardaron todas las graficas y codigos en:\n%s', zip_file), 'Descarga ZIP Completada');
        catch ME
            edtCarpeta.Value = old_dir;
            agregarLog(['Error al crear ZIP: ', ME.message]);
        end
    end

    %% 3. FUNCION DE ANIMACION EN VIVO DEL RADAR SATELITAL (PESTANA 4)
    function animarRadarSatelital()
        dist_ini = sldSatDist.Value;
        vel_kmd  = ddCorriente.Value;
        dias_tot = dist_ini / vel_kmd;
        pasos = 35;
        for k = 0:pasos
            if ~isvalid(fig), break; end
            frac = k / pasos;
            dist_actual = dist_ini * (1 - frac);
            actualizarRadarSatelital(dist_actual, frac * dias_tot);
            drawnow; pause(0.04);
        end
        actualizarRadarSatelital(sldSatDist.Value, 0);
    end

    function actualizarRadarSatelital(dist_km, dias_transcurridos)
        if nargin < 1, dist_km = sldSatDist.Value; end
        if nargin < 2, dias_transcurridos = 0; end

        ton_sat_ini = sldSatTon.Value;
        vel_kmd     = ddCorriente.Value;
        cap_planta_td = sldMasa.Value / 1000;

        lon_qroo = -86.87; lat_qroo = 20.85;
        frac_ruta = min(max(dist_km / 3200, 0), 1);
        lon_mancha = lon_qroo + frac_ruta * (-25.0 - lon_qroo);
        lat_mancha = lat_qroo + frac_ruta * (10.0 - lat_qroo);

        if dist_km > 1800, zona_txt = 'Atlantico Central';
        elseif dist_km > 850, zona_txt = 'Caribe Oriental';
        elseif dist_km > 250, zona_txt = 'Caribe Occidental';
        else, zona_txt = 'Corriente de Yucatan (Inminente)';
        end

        lblSatTon.Text  = sprintf('%s Ton humedas', formatMiles(ton_sat_ini));
        lblSatDist.Text = sprintf('%.0f km (%s)', dist_km, zona_txt);

        dias_eta  = dist_km / vel_kmd;
        horas_eta = dias_eta * 24;
        ton_al_arribo = ton_sat_ini * exp(0.004 * dias_eta);

        switch ddMetodo.Value
            case 'barreras', ef_captura = 0.72; hum_ini = 0.870; frac_arena = 0.03; label_cap = 'Barreras Flotantes U/V (72%)';
            case 'mar',      ef_captura = 0.45; hum_ini = 0.891; frac_arena = 0.01; label_cap = 'Barcos Offshore (45%)';
            case 'manual',   ef_captura = 0.60; hum_ini = 0.850; frac_arena = 0.14; label_cap = 'Brigadas Playa (60%)';
            case 'mecanico', ef_captura = 0.85; hum_ini = 0.800; frac_arena = 0.25; label_cap = 'Maquinaria Playa (85%)';
        end

        ton_recolectadas = ton_al_arribo * ef_captura;
        ton_arena_imp    = ton_recolectadas * (frac_arena + 0.005);
        ton_biomasa_hum  = ton_recolectadas - ton_arena_imp;
        ton_agua_inicial = ton_biomasa_hum * hum_ini;
        ton_materia_seca = ton_biomasa_hum * (1 - hum_ini);

        ton_post_centrif = ton_materia_seca / (1 - 0.579);
        ton_feedstock_18 = ton_materia_seca / (1 - 0.181);
        agua_evaporar_solar = ton_post_centrif - ton_feedstock_18;
        dias_proceso_planta = ton_recolectadas / max(cap_planta_td, 0.1);

        cla(axSatMapa); hold(axSatMapa, 'on'); grid(axSatMapa, 'on');
        set(axSatMapa, 'Color', [0.06 0.16 0.26]);
        patch(axSatMapa, [-98 -85 -85 -78 -75 -98], [15 15 22 25 30 30], [0.22 0.32 0.24], 'EdgeColor', [0.4 0.6 0.4]);
        patch(axSatMapa, [-80 -50 -35 -55 -75], [10 12 -5 -15 0], [0.22 0.32 0.24], 'EdgeColor', [0.4 0.6 0.4]);
        patch(axSatMapa, [-28 -18 -18 -28], [5 5 20 20], [0.28 0.30 0.22], 'EdgeColor', [0.5 0.5 0.4]);
        plot(axSatMapa, [-25, lon_qroo], [10, lat_qroo], '--', 'Color', [0.3 0.8 1.0], 'LineWidth', 1.4);
        theta = linspace(0, 2*pi, 80);
        for r_deg = [3, 8, 15, 25]
            plot(axSatMapa, lon_qroo + r_deg*cos(theta), lat_qroo + r_deg*sin(theta)*0.85, ':', 'Color', [0.2 0.6 0.7]);
        end
        sz_mancha = 120 + (ton_sat_ini / 15000) * 450;
        scatter(axSatMapa, lon_mancha, lat_mancha, sz_mancha, [0.95 0.55 0.10], 'filled', 'MarkerFaceAlpha', 0.78, 'MarkerEdgeColor', 'y', 'LineWidth', 1.5);
        plot(axSatMapa, lon_qroo, lat_qroo, 'rp', 'MarkerSize', 14, 'MarkerFaceColor', 'r');
        text(axSatMapa, lon_mancha, lat_mancha + 2.3, sprintf('MANCHA SATELITAL\n%.0f Ton | ETA: %.1f dias', ton_al_arribo, dias_eta), ...
             'Color', 'y', 'FontWeight', 'bold', 'FontSize', 8.5, 'HorizontalAlignment', 'center');
        xlim(axSatMapa, [-95 -20]); ylim(axSatMapa, [2 28]);
        axSatMapa.XColor = 'w'; axSatMapa.YColor = 'w';
        title(axSatMapa, sprintf('Radar Satelital: Arribo en %.1f dias (%.0f h) a %.1f km/d', dias_eta, horas_eta, vel_kmd), 'Color', [0.1 0.2 0.35]);
        hold(axSatMapa, 'off');

        cats_pron = reordercats(categorical({'1. Arribo Mar', '2. Captura Bruta', '3. Post-Centrif (57.9%)', '4. Seco Solar (18.1%)'}), ...
                                {'1. Arribo Mar', '2. Captura Bruta', '3. Post-Centrif (57.9%)', '4. Seco Solar (18.1%)'});
        mat_pron = [
            ton_al_arribo*(1-0.891), ton_al_arribo*0.891, 0;
            ton_materia_seca,        ton_agua_inicial,    ton_arena_imp;
            ton_materia_seca,        ton_post_centrif - ton_materia_seca, 0;
            ton_materia_seca,        ton_feedstock_18 - ton_materia_seca, 0
        ];
        b_sat = bar(axSatHumedad, cats_pron, mat_pron, 'stacked');
        b_sat(1).FaceColor = [0.18 0.58 0.34]; b_sat(2).FaceColor = [0.20 0.65 0.88]; b_sat(3).FaceColor = [0.85 0.68 0.35];
        ylabel(axSatHumedad, 'Toneladas (Ton)');
        title(axSatHumedad, sprintf('Pronostico de Humedad y Masa Util (%.1f%% -> 18.1%%)', hum_ini*100));
        legend(axSatHumedad, {'Sargazo Seco Puro', 'Agua (Humedad)', 'Arena / Impurezas'}, 'Location', 'northeast');
        grid(axSatHumedad, 'on');

        txtSatBoletin.Value = {
            sprintf('BOLETIN SATELITAL Y BALANCE PRONOSTICADO [t sim: %.1f d]:', dias_transcurridos), ...
            sprintf('1. Tiempo de Arribo (ETA): Distancia = %.0f km | Velocidad neta = %.1f km/dia -> Llegada en %.1f dias (%.0f horas).', dist_km, vel_kmd, dias_eta, horas_eta), ...
            sprintf('2. Crecimiento en Transito: Mancha de %.0f Ton crecera a %.0f Ton humedas al tocar costa (Sargassum Hub / Appendini, 2024).', ton_sat_ini, ton_al_arribo), ...
            sprintf('3. Intercepcion (%s): %.0f Ton brutas -> %.0f Ton agua inicial (%.1f%%), %.0f Ton arena/plasticos y %.1f Ton materia seca pura.', label_cap, ton_recolectadas, ton_agua_inicial, hum_ini*100, ton_arena_imp, ton_materia_seca), ...
            sprintf('4. Procesamiento (Sanabria-Perez et al., 2026): Post-centrifuga (%.1f Ton) y secado solar 36h (18.1%% hum.) -> %.1f Ton feedstock seco (evapora %.1f Ton agua). Procesamiento total: %.1f dias.', ton_post_centrif, ton_feedstock_18, agua_evaporar_solar, dias_proceso_planta)
        };
    end

    %% 4. ACTUALIZACION GENERAL DEL DASHBOARD
    function actualizarDashboard(~, ~)
        cap_td = sldMasa.Value / 1000;
        lblMasaVal.Text = sprintf('%.0f kg/d (%.2f Ton/d)', sldMasa.Value, cap_td);
        lblAsVal.Text   = sprintf('%.1f ppm', sldAs.Value);

        p.masa_inicial_kg      = sldMasa.Value;
        p.metodo_recoleccion   = ddMetodo.Value;
        p.aplicar_lavado_solar = chkLavado.Value;
        p.arsenico_ppm         = sldAs.Value;
        p.mes_operacion        = ddMes.Value;

        res = motorSimulacion(p);
        [maq_lista, total_maq_usd, total_kw] = obtenerMaquinariaYCostos(cap_td);
        modelos6 = evaluar6ModelosEconomicos(cap_td, sldAs.Value);
        sub6 = calcularSubproductosPorEtapa(cap_td, ddMetodo.Value);

        txtKPI.Value = {
            '=== BALANCE Y CAPEX ACTUAL ===', ...
            sprintf('• Capacidad Planta: %.2f Ton/dia', cap_td), ...
            sprintf('• Arena/Sedimento: %.1f kg/d', res.balance.arena_kg), ...
            sprintf('• Sargazo Seco Puro: %.1f kg/d', res.balance.sargazo_seco_puro_kg), ...
            sprintf('• Biochar Producido: %.1f kg/d', sub6.biochar_kgd), ...
            sprintf('• Bio-Oil + Syngas: %.1f kg/d', sub6.biooil_kgd + sub6.syngas_kgd), ...
            sprintf('• Agua Condensada: %.0f L/d', sub6.agua_cond_solar_Ld + sub6.agua_cond_pirol_Ld), ...
            '-----------------------------', ...
            sprintf('• CAPEX Maquinaria: $%s USD', formatMiles(total_maq_usd)), ...
            sprintf('• Mejor VAN (Circular): $%+.0f kUSD', modelos6(6).van_kusd), ...
            sprintf('• TIR Modelo Circular: %.1f%%', modelos6(6).tir_pct)
        };

        %% --- PESTANA 1 ---
        datos_frac = [res.balance.sargazo_seco_puro_kg, ...
                      res.balance.masas_etapas_kg(1) - res.balance.sargazo_seco_puro_kg, ...
                      res.balance.arena_kg, res.balance.bio_ajena_kg, res.balance.plastico_kg];
        bar(axBalance, datos_frac, 'FaceColor', [0.16 0.52 0.34]);
        axBalance.XTickLabel = {'Sargazo Seco', 'Agua Inicial', 'Arena', 'Pastos/Algas', 'Plasticos'};
        title(axBalance, 'Fraccionamiento Gravimetrico Inicial (kg)');
        ylabel(axBalance, 'Masa (kg)'); grid(axBalance, 'on');

        plot(axEtapas, 1:5, res.balance.humedades_pct, '-o', 'LineWidth', 2.5, 'MarkerSize', 7, 'Color', [0.05 0.45 0.70]);
        axEtapas.XTick = 1:5;
        axEtapas.XTickLabel = {'1.Fresco', '2.Playa', '3.Recep.', '4.Centrif.', '5.Solar'};
        ylim(axEtapas, [0 100]);
        title(axEtapas, 'Evolucion de Humedad en 5 Etapas (% Base Humeda)');
        ylabel(axEtapas, 'Humedad (%)'); grid(axEtapas, 'on');

        barh(axPlast, [90 9 1 0; 47 41 12 0; 70 22 6 2]);
        axPlast.YTickLabel = {'Plasticos Tamano (%)', 'Polimeros PE/PP (%)', 'Morfotipos Sargazo (%)'};
        legend(axPlast, {'Micro(90%) / PE(47%) / S.fluitans III(70%)', ...
                         'Meso(9%) / PP(41%) / S.natans I(22%)', ...
                         'Macro(1%) / Otros(12%) / S.natans VIII(6%)', ...
                         'Otras spp (2%)'}, 'Location', 'eastoutside');
        title(axPlast, 'Distribucion de Morfotipos (Garcia-Sanchez 2020) y Plasticos (Osorio-Ruiz 2024)');
        grid(axPlast, 'on');

        %% --- PESTANA 2 ---
        idxE = ddEtapaAs.Value;
        As0 = p.arsenico_ppm;
        etapas_info = {
            struct('nombre','1. Tamizado Vibratorio','rem_As',0.08,'rem_Sal',0.05,'costo',3.8,'agua',0.0,'viab_score',95, ...
                   'mecanismo','Cribado mecanico en seco/humedo (malla 2-5 mm). Separa arena, conchas y microplasticos con As particulado.', ...
                   'viabilidad','ALTA VIABILIDAD (Indispensable): Bajo costo ($3.8/t), cero agua y protege equipos posteriores.'),
            struct('nombre','2. Prensa de Tornillo','rem_As',0.22,'rem_Sal',0.48,'costo',6.0,'agua',0.0,'viab_score',90, ...
                   'mecanismo','Compresion mecanica continua que exprime 35-45% del agua intracelular y arsenato/arsenito soluble.', ...
                   'viabilidad','ALTA VIABILIDAD: Baja humedad de 89% a 70%, ahorra 45% energia en secado y remueve 22% de As sin quimicos.'),
            struct('nombre','3. Lavado Contracorriente 3E','rem_As',0.32,'rem_Sal',0.92,'costo',8.5,'agua',1.5,'viab_score',85, ...
                   'mecanismo','Lavado en 3 tanques en serie con recirculacion (1.5 m3/t neto). Disuelve sales superficiales (Na, Cl) y As soluble.', ...
                   'viabilidad','VIABILIDAD MEDIA-ALTA: Elimina 92% de sales (evita corrosion), pero insuficiente solo si As inicial > 120 ppm.'),
            struct('nombre','4. Lixiviacion Acida Diluida','rem_As',0.68,'rem_Sal',0.94,'costo',24.0,'agua',4.2,'viab_score',78, ...
                   'mecanismo','Inmersion en acido citrico o HCl diluido (pH 2.5-3.5) + enjuague. Libera el As unido a alginatos y fucoidanos.', ...
                   'viabilidad','VIABILIDAD CONDICIONADA: Necesaria cuando el lote tiene >130 ppm As. Exige tanques HDPE/FRP y neutralizacion.'),
            struct('nombre','5. Acido 2 Etapas + Quelante','rem_As',0.88,'rem_Sal',0.96,'costo',38.0,'agua',4.0,'viab_score',65, ...
                   'mecanismo','Doble extraccion acida con agente quelante (EDTA / citrato). Extrae As inorganico y organoarsenicales.', ...
                   'viabilidad','VIABILIDAD ESPECIALIZADA: Logra Biochar Grado 1 (<13 ppm As) desde sargazo de 160+ ppm, elevando OPEX en $38/t.'),
            struct('nombre','6. Centrifuga Decantadora','rem_As',0.18,'rem_Sal',0.35,'costo',9.2,'agua',0.0,'viab_score',88, ...
                   'mecanismo','Separacion solido-liquido a 3,000 G tras el lavado. Evita reabsorcion de As disuelto durante el secado.', ...
                   'viabilidad','ALTA VIABILIDAD: Entrega torta al 62% de humedad y concentra el As en un licor manejable para PTAR.')
        };

        E_sel = etapas_info{idxE};
        b_det = bar(axAsEtapaDetalle, [As0, As0*(1-E_sel.rem_As), As0*E_sel.rem_As], 'FaceColor', 'flat');
        b_det.CData(1,:) = [0.45 0.45 0.50]; b_det.CData(2,:) = [0.80 0.25 0.20]; b_det.CData(3,:) = [0.15 0.65 0.45];
        axAsEtapaDetalle.XTick = 1:3; axAsEtapaDetalle.XTickLabel = {'As Entrada', 'As Remanente', 'As Extraido'};
        ylabel(axAsEtapaDetalle, 'Concentracion (ppm)');
        title(axAsEtapaDetalle, sprintf('%s | Remocion As: %.0f%% | Costo: $%.1f/t', E_sel.nombre, E_sel.rem_As*100, E_sel.costo));
        grid(axAsEtapaDetalle, 'on');

        rem_vec = cellfun(@(x) x.rem_As, etapas_info);
        viab_vec = cellfun(@(x) x.viab_score, etapas_info);
        As_biochar_vec = As0 * (1 - rem_vec) * 2.3;

        yyaxis(axAsLineaTotal, 'left');
        bar(axAsLineaTotal, 1:6, As_biochar_vec, 'FaceColor', [0.78 0.28 0.25]);
        hold(axAsLineaTotal, 'on');
        yline(axAsLineaTotal, 100, 'r--', 'Lim. Industrial (100 ppm)', 'LineWidth', 1.5);
        yline(axAsLineaTotal, 13, 'g--', 'Lim. Agricola (13 ppm)', 'LineWidth', 1.5);
        hold(axAsLineaTotal, 'off');
        ylabel(axAsLineaTotal, 'As en Biochar (ppm)');

        yyaxis(axAsLineaTotal, 'right');
        plot(axAsLineaTotal, 1:6, viab_vec, 'b-s', 'LineWidth', 2.2, 'MarkerSize', 8, 'MarkerFaceColor', 'b');
        ylim(axAsLineaTotal, [0 110]);
        ylabel(axAsLineaTotal, 'Viabilidad (%)');
        axAsLineaTotal.XTick = 1:6; axAsLineaTotal.XTickLabel = {'1.Tamiz', '2.Prensa', '3.Lava 3E', '4.Acido 1E', '5.Acido+Quel', '6.Centrif.'};
        title(axAsLineaTotal, 'Comparativa: As en Biochar vs. Viabilidad por Etapa');
        grid(axAsLineaTotal, 'on');

        txtViabilidadAs.Value = {
            sprintf('FICHA TECNICA DE ETAPA: %s', upper(E_sel.nombre)), ...
            ['• Mecanismo: ', E_sel.mecanismo], ...
            sprintf('• Balance As (Lote %.1f ppm): Entra %.1f ppm -> Sale en biomasa %.1f ppm (Extraido: %.1f ppm).', As0, As0, As0*(1-E_sel.rem_As), As0*E_sel.rem_As), ...
            ['• Viabilidad: ', E_sel.viabilidad]
        };

        %% --- PESTANA 3 ---
        cla(axRutas); hold(axRutas, 'on'); grid(axRutas, 'on'); set(axRutas, 'Color', [0.88 0.94 0.98]);
        lon_ruta = [-15, -38, -60, -78, -87.1, -90.5]; lat_ruta = [8, 11, 14, 17, 20.8, 24.5];
        nombres_ruta = {'1. Africa Oeste', '2. Atlantico Central', '3. Caribe Oriental', '4. Caribe Occidental', '5. Caribe Mexicano (Q. Roo)', '6. Golfo de Mexico'};
        patch(axRutas, [-98 -85 -85 -78 -75 -98], [15 15 22 25 30 30], [0.82 0.86 0.78], 'EdgeColor', [0.5 0.5 0.5]);
        patch(axRutas, [-80 -50 -35 -55 -75], [10 12 -5 -15 0], [0.82 0.86 0.78], 'EdgeColor', [0.5 0.5 0.5]);
        patch(axRutas, [-18 -5 -5 -18], [5 5 22 22], [0.88 0.84 0.74], 'EdgeColor', [0.5 0.5 0.5]);
        plot(axRutas, lon_ruta, lat_ruta, '--o', 'LineWidth', 2.5, 'Color', [0.75 0.35 0.05], 'MarkerSize', 8, 'MarkerFaceColor', [0.95 0.55 0.1]);
        plot(axRutas, -87.1, 20.8, 'rp', 'MarkerSize', 15, 'MarkerFaceColor', 'r');
        for k = 1:numel(lon_ruta)
            text(axRutas, lon_ruta(k), lat_ruta(k)+1.6, nombres_ruta{k}, 'FontSize', 7.5, 'FontWeight', 'bold', 'HorizontalAlignment', 'center');
        end
        xlim(axRutas, [-98 -4]); ylim(axRutas, [-8 30]);
        title(axRutas, 'Ruta del Gran Cinturon de Sargazo del Atlantico'); hold(axRutas, 'off');

        meses_lbl = {'Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'};
        perfil_base = [0.15, 0.15, 0.20, 0.55, 0.75, 0.90, 1.00, 0.95, 0.80, 0.40, 0.25, 0.15];
        b3 = bar(axMesZona, 1:12, [perfil_base'*65, perfil_base'*50, perfil_base'*30], 'stacked');
        b3(1).FaceColor = [0.10 0.45 0.65]; b3(2).FaceColor = [0.20 0.68 0.55]; b3(3).FaceColor = [0.85 0.65 0.25];
        hold(axMesZona, 'on');
        xline(axMesZona, p.mes_operacion, 'r--', sprintf('Mes Activo (%s)', meses_lbl{p.mes_operacion}), 'LineWidth', 2);
        hold(axMesZona, 'off');
        axMesZona.XTick = 1:12; axMesZona.XTickLabel = meses_lbl;
        ylabel(axMesZona, 'Arribo Estimado (ton/dia)'); title(axMesZona, 'Distribucion Mensual por Corredor Costero (Q. Roo)');
        legend(axMesZona, {'Norte (Cancun/Pto. Morelos)', 'Centro (Playa/Tulum)', 'Sur (Mahahual)'}, 'Location', 'northwest');
        grid(axMesZona, 'on');

        txtImpacto.Value = {
            'DINAMICA OCEANOGRAFICA Y ESTACIONALIDAD EN EL CARIBE MEXICANO (Secciones 5, 6 y 7):', ...
            '• Origen: Gran Cinturon de Sargazo del Atlantico Tropical (desde 2011 entre Africa Occidental y el Caribe).', ...
            '• Transporte: Corriente de Yucatan y vientos alisios empujan el sargazo hacia la costa norte-centro de Quintana Roo.', ...
            '• Estacionalidad: Ene-Mar (15-20%); Abr-May (incremento acelerado); Jun-Sep (pico maximo 80-100%); Oct-Dic (descenso).'
        };

        %% --- PESTANA 4 ---
        actualizarRadarSatelital(sldSatDist.Value, 0);

        %% --- PESTANA 5 ---
        lblCapTitulo.Text = sprintf('MAQUINARIA NECESARIA Y COSTOS CAPEX PARA %.2f TON/DIA (TOTAL: $%s USD)', cap_td, formatMiles(total_maq_usd));
        datos_tbl_maq = cell(numel(maq_lista), 6);
        costos_vec = zeros(numel(maq_lista), 1);
        nombres_maq_cortos = cell(numel(maq_lista), 1);
        for im = 1:numel(maq_lista)
            m = maq_lista(im);
            datos_tbl_maq{im, 1} = sprintf('M-0%d', im);
            datos_tbl_maq{im, 2} = m.nombre;
            datos_tbl_maq{im, 3} = m.material;
            datos_tbl_maq{im, 4} = sprintf('%.1f kW', m.kw);
            datos_tbl_maq{im, 5} = m.capacidad;
            datos_tbl_maq{im, 6} = sprintf('$%s', formatMiles(m.costo_usd));
            costos_vec(im) = m.costo_usd / 1000;
            nombres_maq_cortos{im} = m.corto;
        end
        tblMaq.Data = datos_tbl_maq;

        barh(axCapexMaq, categorical(nombres_maq_cortos, fliplr(nombres_maq_cortos)), fliplr(costos_vec), 'FaceColor', [0.16 0.42 0.65]);
        xlabel(axCapexMaq, 'Costo Estimado de Equipo (Miles de USD)');
        title(axCapexMaq, sprintf('Inversion por Maquina (CAPEX Equipos = $%.1f kUSD)', total_maq_usd/1000));
        grid(axCapexMaq, 'on');

        txtMaqInfo.Value = {
            'ESPECIFICACIONES DE INGENIERIA Y MATERIALES:', ...
            '• Resistencia a Corrosion Marina y Acida: Debido a cloruros (NaCl) y lavado acido para remover Arsenico, todas las partes humedas deben fabricarse en Acero Inoxidable 316L, HDPE o FRP.', ...
            sprintf('• Escalamiento Economico (Regla 0.6): Calculado dinamicamente para %.2f Ton/dia.', cap_td), ...
            sprintf('• Inversion Total Maquinaria: $%s USD', formatMiles(total_maq_usd)), ...
            sprintf('• CAPEX Total Llave en Mano (+22%%): $%s USD', formatMiles(total_maq_usd * 1.22)), ...
            sprintf('• Potencia Electrica Total: %.1f kW', total_kw)
        };

        %% --- PESTANA 6: 6 MODELOS ECONOMICOS Y ECONOMIA CIRCULAR ---
        datos_m6 = cell(6, 9);
        opex_v = zeros(6,1); ing_v = zeros(6,1); van_v = zeros(6,1); capex_v = zeros(6,1);
        nombres_m6 = {'M1: Base Ind.', 'M2: Agricola+CDR', 'M3: Gases+Oil+H2O', 'M4: Biorrefineria', 'M5: Bajo CAPEX', 'M6: CIRCULAR'};

        for k = 1:6
            mk = modelos6(k);
            datos_m6{k,1} = mk.nombre;
            datos_m6{k,2} = mk.cadena_pre;
            datos_m6{k,3} = mk.productos;
            datos_m6{k,4} = sprintf('$%.1f', mk.opex_t);
            datos_m6{k,5} = sprintf('$%.1f', mk.ing_t);
            datos_m6{k,6} = sprintf('$%+.1f', mk.margen_t);
            datos_m6{k,7} = sprintf('$%.0f k', mk.capex_kusd);
            datos_m6{k,8} = sprintf('$%+.0f k', mk.van_kusd);
            datos_m6{k,9} = sprintf('%.1f%%', mk.tir_pct);

            opex_v(k)  = mk.opex_t;
            ing_v(k)   = mk.ing_t;
            van_v(k)   = mk.van_kusd;
            capex_v(k) = mk.capex_kusd;
        end
        tblModelosEcon.Data = datos_m6;

        cats_m6 = reordercats(categorical(nombres_m6), nombres_m6);
        b_ec1 = bar(axEconBarras, cats_m6, [opex_v, ing_v]);
        b_ec1(1).FaceColor = [0.82 0.30 0.28];
        b_ec1(2).FaceColor = [0.16 0.58 0.36];
        ylabel(axEconBarras, 'USD por Tonelada Humeda ($/t)');
        title(axEconBarras, sprintf('OPEX vs. Ingresos Totales por Tonelada (As = %.1f ppm)', sldAs.Value));
        legend(axEconBarras, {'Costo Operativo (OPEX $/t)', 'Ingresos Totales ($/t)'}, 'Location', 'northwest');
        grid(axEconBarras, 'on');

        b_ec2 = bar(axEconVAN, cats_m6, [capex_v, van_v]);
        b_ec2(1).FaceColor = [0.45 0.50 0.58];
        b_ec2(2).FaceColor = [0.10 0.48 0.72];
        ylabel(axEconVAN, 'Miles de USD (kUSD)');
        title(axEconVAN, sprintf('Inversion (CAPEX) vs. Valor Actual Neto 10 Anos (%.1f t/d)', cap_td));
        legend(axEconVAN, {'CAPEX Inicial (kUSD)', 'VAN a 10 Anos (kUSD)'}, 'Location', 'northwest');
        grid(axEconVAN, 'on');

        sel_m = modelos6(ddModeloDetalle.Value);
        txtDetalleModelo.Value = {
            sprintf('DESGLOSE ECONOMICO Y DE FLUJO: %s', upper(sel_m.nombre)), ...
            ['• Cadena de Recoleccion y Limpieza: ', sel_m.cadena_pre], ...
            ['• Flujo de Productos, Gases y Agua Condensada: ', sel_m.flujo_detalle], ...
            sprintf('• Estructura por Tonelada Humeda: Costo OPEX = $%.2f/t | Ingresos = $%.2f/t | Margen Neto = $%+.2f/t.', sel_m.opex_t, sel_m.ing_t, sel_m.margen_t), ...
            sprintf('• Rentabilidad a 10 Anos (%.1f t/d): CAPEX = $%.1f kUSD | VAN (12%%) = $%+.1f kUSD | TIR = %.1f%% | Payback = %.1f anos.', cap_td, sel_m.capex_kusd, sel_m.van_kusd, sel_m.tir_pct, sel_m.payback_yr)
        };

        %% --- PESTANA 7: SUBPRODUCTOS EXTRAIBLES EN CADA ETAPA ---
        lblSubTitulo.Text = sprintf('TODO LO QUE SE PUEDE SACAR DEL SARGAZO EN CADA ETAPA (LOTE: %.2f TON/DIA | METODO: %s)', cap_td, upper(ddMetodo.Value));
        tblSubEtapas.Data = sub6.tabla;

        cats_sol = reordercats(categorical({'Biochar', 'Bio-Oil', 'Syngas', 'Alginatos/Fuc.', 'Arena/Pastos', 'Plasticos PE/PP'}), ...
                               {'Biochar', 'Bio-Oil', 'Syngas', 'Alginatos/Fuc.', 'Arena/Pastos', 'Plasticos PE/PP'});
        vals_sol = [sub6.biochar_kgd, sub6.biooil_kgd, sub6.syngas_kgd, sub6.alginato_kgd, sub6.arena_pastos_kgd, sub6.plasticos_kgd];
        b_sub1 = bar(axSubSolidos, cats_sol, vals_sol, 'FaceColor', 'flat');
        b_sub1.CData(1,:) = [0.18 0.22 0.25];
        b_sub1.CData(2,:) = [0.65 0.32 0.12];
        b_sub1.CData(3,:) = [0.85 0.55 0.15];
        b_sub1.CData(4,:) = [0.15 0.62 0.45];
        b_sub1.CData(5,:) = [0.78 0.72 0.45];
        b_sub1.CData(6,:) = [0.25 0.52 0.78];
        ylabel(axSubSolidos, 'Produccion Diaria (kg/dia)');
        title(axSubSolidos, 'Fracciones Solidas y Gaseosas Obtenidas por Dia (kg/d)');
        grid(axSubSolidos, 'on');

        cats_liq = reordercats(categorical({'Licor Prensado (K/Manitol)', 'Agua Cond. Solar (Destilada)', 'Agua Cond. Pirolitica', 'Vinagre Madera (Ac. Pirol.)'}), ...
                               {'Licor Prensado (K/Manitol)', 'Agua Cond. Solar (Destilada)', 'Agua Cond. Pirolitica', 'Vinagre Madera (Ac. Pirol.)'});
        vals_liq = [sub6.licor_prensa_Ld, sub6.agua_cond_solar_Ld, sub6.agua_cond_pirol_Ld, sub6.vinagre_madera_Ld];
        b_sub2 = bar(axSubLiquidos, cats_liq, vals_liq, 'FaceColor', 'flat');
        b_sub2.CData(1,:) = [0.22 0.65 0.42];
        b_sub2.CData(2,:) = [0.12 0.58 0.85];
        b_sub2.CData(3,:) = [0.28 0.45 0.75];
        b_sub2.CData(4,:) = [0.62 0.28 0.22];
        ylabel(axSubLiquidos, 'Volumen Recuperable (Litros/dia)');
        title(axSubLiquidos, 'Corrientes Liquidas y Agua Condensada Extraible (L/d)');
        grid(axSubLiquidos, 'on');

        idxSub = ddEtapaSub.Value;
        txtDetalleSub.Value = sub6.fichas{idxSub};
    end

    sldMasa.ValueChangedFcn         = @actualizarDashboard;
    ddMetodo.ValueChangedFcn        = @actualizarDashboard;
    chkLavado.ValueChangedFcn       = @actualizarDashboard;
    sldAs.ValueChangedFcn           = @actualizarDashboard;
    ddMes.ValueChangedFcn           = @actualizarDashboard;
    ddEtapaAs.ValueChangedFcn       = @actualizarDashboard;
    sldSatTon.ValueChangedFcn       = @(~,~) actualizarRadarSatelital(sldSatDist.Value, 0);
    sldSatDist.ValueChangedFcn      = @(~,~) actualizarRadarSatelital(sldSatDist.Value, 0);
    ddCorriente.ValueChangedFcn     = @(~,~) actualizarRadarSatelital(sldSatDist.Value, 0);
    ddModeloDetalle.ValueChangedFcn = @actualizarDashboard;
    ddEtapaSub.ValueChangedFcn      = @actualizarDashboard;

    actualizarDashboard();
end

%% ========================================================================
%  SIMULACION MONTE CARLO (2,000 ESCENARIOS) Y VENTANA CON 4 GRAFICAS EXPLICADAS
%  ========================================================================
function ejecutarModeloIntegral(fig, cap_td)
    if nargin < 2 || isempty(cap_td), cap_td = 10.0; end
    d = uiprogressdlg(fig, 'Title', 'Ejecutando PyroCell Modelo Integral + Monte Carlo', ...
        'Message', 'Evaluando 140 rutas tecnologicas y 2,000 escenarios estocasticos Monte Carlo...', 'Indeterminate', 'on');
    try
        RES = pyrocell_modelo(cap_td);
        assignin('base', 'RES_PyroCell', RES);
        close(d);
        mostrarGraficasMonteCarlo(RES);
    catch ME
        close(d); uialert(fig, ME.message, 'Error en Monte Carlo');
    end
end

function RES = pyrocell_modelo(cap_td)
    if nargin < 1 || isempty(cap_td), cap_td = 10.0; end
    rng(7); P = parametros(); nC = numel(P.C); nW = numel(P.W); nD = numel(P.D);
    N = nC*nW*nD; IC = zeros(N,1); IW = IC; ID = IC; MARG = IC; AS = IC; WAT = IC; KWH = IC; CHR = IC;
    k = 0;
    for ic = 1:nC, for iw = 1:nW, for id = 1:nD
        k = k + 1; R = cadena(ic, iw, id, P.T_op, P);
        IC(k)=ic; IW(k)=iw; ID(k)=id; MARG(k)=R.margin; AS(k)=R.As_char; WAT(k)=R.fresh_m3; KWH(k)=R.kWh_tot; CHR(k)=R.char_kg;
    end, end, end
    SC = P.w.margin*nrm(MARG) + P.w.clean*(1-nrm(AS)) + P.w.water*(1-nrm(WAT)) + P.w.yield*nrm(CHR) + P.w.energy*(1-nrm(KWH));
    [~, ord] = sort(SC, 'descend'); b = ord(1); ibest = [IC(b) IW(b) ID(b)];
    Rbest = cadena(ibest(1), ibest(2), ibest(3), 500, P);
    Eopt = planta(Rbest, cap_td, P, P.tip);

    % --- SIMULACION MONTE CARLO REAL (2,000 ITERACIONES) ---
    N_mc = 2000;
    van_mc     = zeros(N_mc, 1);
    as_char_mc = zeros(N_mc, 1);
    margen_mc  = zeros(N_mc, 1);

    f_oferta   = max(0.45, min(1.55, 1.0 + 0.18*randn(N_mc, 1)));
    f_as_ini   = max(60,   min(290,  162.4 + 38.0*randn(N_mc, 1)));
    f_p_char   = max(0.65, min(1.40, 1.0 + 0.14*randn(N_mc, 1)));
    f_p_cred   = max(0.40, min(1.70, 1.0 + 0.25*randn(N_mc, 1)));
    f_tipping  = max(10.0, min(40.0, 22.0 + 5.5*randn(N_mc, 1)));
    f_capex_m  = max(0.80, min(1.35, 1.0 + 0.10*randn(N_mc, 1)));

    for m = 1:N_mc
        Pm = P;
        Pm.supply_annual = P.supply_annual * f_oferta(m);
        Pm.F.As_ppm      = f_as_ini(m);
        Pm.pr.char1      = P.pr.char1 * f_p_char(m);
        Pm.pr.char2      = P.pr.char2 * f_p_char(m);
        Pm.pr.credit     = P.pr.credit * f_p_cred(m);
        Pm.capex_mult    = f_capex_m(m);

        Rm = cadena(ibest(1), ibest(2), ibest(3), 500, Pm);
        Em = planta(Rm, cap_td, Pm, f_tipping(m));

        van_mc(m)     = Em.NPV / 1000;
        as_char_mc(m) = Rm.As_char;
        margen_mc(m)  = Rm.margin;
    end

    vars_mc = [f_oferta, f_p_char, f_tipping, f_as_ini, f_p_cred, f_capex_m];
    nombres_vars = {'Oferta Anual Sargazo', 'Precio Venta Biochar', 'Tarifa Municipal (Tipping)', ...
                    'Arsenico Inicial (ppm)', 'Precio Bonos Carbono', 'Desviacion CAPEX'};
    corrs = zeros(numel(nombres_vars), 1);
    for iv = 1:numel(nombres_vars)
        c_mat = corrcoef(vars_mc(:, iv), van_mc);
        corrs(iv) = c_mat(1, 2);
    end
    [~, idx_s] = sort(abs(corrs), 'ascend');

    RES.P = P; RES.best = ibest; RES.Topt = 500; RES.R = Rbest; RES.E_comercial = Eopt;
    RES.cap_td = cap_td;
    RES.rutas140 = struct('MARG', MARG, 'AS', AS, 'WAT', WAT, 'SC', SC, 'best_idx', b);
    RES.mc = struct('N', N_mc, 'van_kusd', van_mc, 'as_char_ppm', as_char_mc, 'margen_t', margen_mc, ...
                    'sens_corrs', corrs(idx_s), 'sens_nombres', {nombres_vars(idx_s)});
end

function figMC = mostrarGraficasMonteCarlo(RES)
    mc = RES.mc;
    r140 = RES.rutas140;
    ruta_nom = sprintf('%s + %s + %s (%d C)', ...
        RES.P.C(RES.best(1)).short, RES.P.W(RES.best(2)).short, RES.P.D(RES.best(3)).short, RES.Topt);

    figMC = figure('Name', sprintf('PyroCell - Analisis Estocastico Monte Carlo (2,000 Escenarios) | Planta %.1f Ton/dia', RES.cap_td), ...
                   'Color', [0.95 0.96 0.98], 'Position', [35 25 1360 790]);

    p10_van = prctile(mc.van_kusd, 10);
    p50_van = prctile(mc.van_kusd, 50);
    p90_van = prctile(mc.van_kusd, 90);
    prob_pos = mean(mc.van_kusd > 0) * 100;
    prob_as_ag  = mean(mc.as_char_ppm <= 13) * 100;
    prob_as_ind = mean(mc.as_char_ppm <= 100) * 100;

    ax1 = subplot('Position', [0.06 0.56 0.41 0.35], 'Parent', figMC);
    hold(ax1, 'on'); grid(ax1, 'on');
    histogram(ax1, mc.van_kusd, 38, 'FaceColor', [0.14 0.52 0.72], 'EdgeColor', 'w', 'FaceAlpha', 0.85);
    xline(ax1, 0, 'r-', 'Umbral VAN = $0', 'LineWidth', 2.0, 'LabelVerticalAlignment', 'top');
    xline(ax1, p10_van, '--', sprintf('P10: $%.0fk', p10_van), 'Color', [0.85 0.35 0.05], 'LineWidth', 1.8);
    xline(ax1, p50_van, '-',  sprintf('Mediana P50: $%.0fk', p50_van), 'Color', [0.05 0.45 0.20], 'LineWidth', 2.2);
    xline(ax1, p90_van, '--', sprintf('P90: $%.0fk', p90_van), 'Color', [0.10 0.35 0.65], 'LineWidth', 1.8);
    xlabel(ax1, 'Valor Actual Neto a 10 Anos (Miles de USD)');
    ylabel(ax1, 'Frecuencia (Escenarios)');
    title(ax1, sprintf('1. Distribucion del VAN (Prob. Rentable VAN>0: %.1f%%)', prob_pos), 'FontWeight', 'bold');
    hold(ax1, 'off');

    ax2 = subplot('Position', [0.54 0.56 0.42 0.35], 'Parent', figMC);
    hold(ax2, 'on'); grid(ax2, 'on');
    histogram(ax2, mc.as_char_ppm, 35, 'FaceColor', [0.22 0.62 0.42], 'EdgeColor', 'w', 'FaceAlpha', 0.85);
    xline(ax2, 13,  'g--', sprintf('Lim. Agricola Grado 1 (13 ppm | Cumple: %.1f%%)', prob_as_ag), 'LineWidth', 2.0, 'LabelVerticalAlignment', 'top');
    xline(ax2, 100, 'r--', sprintf('Lim. Industrial Grado 2 (100 ppm | Cumple: %.1f%%)', prob_as_ind), 'LineWidth', 1.8, 'LabelVerticalAlignment', 'middle');
    xlabel(ax2, 'Concentracion de Arsenico en Biochar Final (ppm)');
    ylabel(ax2, 'Frecuencia (Lotes Simulados)');
    title(ax2, '2. Riesgo Toxicologico: Arsenico en Biochar (2,000 Lotes)', 'FontWeight', 'bold');
    hold(ax2, 'off');

    ax3 = subplot('Position', [0.06 0.21 0.41 0.27], 'Parent', figMC);
    hold(ax3, 'on'); grid(ax3, 'on');
    b_t = barh(ax3, categorical(mc.sens_nombres, mc.sens_nombres), mc.sens_corrs, 'FaceColor', 'flat');
    for ib = 1:numel(mc.sens_corrs)
        if mc.sens_corrs(ib) >= 0
            b_t.CData(ib,:) = [0.16 0.58 0.38];
        else
            b_t.CData(ib,:) = [0.82 0.28 0.25];
        end
    end
    xline(ax3, 0, 'k-', 'LineWidth', 1.2);
    xlim(ax3, [-1 1]);
    xlabel(ax3, 'Coeficiente de Correlacion con el VAN (-1 a +1)');
    title(ax3, '3. Analisis de Sensibilidad (Tornado): Que Mueve el VAN', 'FontWeight', 'bold');
    hold(ax3, 'off');

    ax4 = subplot('Position', [0.54 0.21 0.42 0.27], 'Parent', figMC);
    hold(ax4, 'on'); grid(ax4, 'on');
    scatter(ax4, r140.AS, r140.MARG, 45, r140.WAT, 'filled', 'MarkerEdgeColor', [0.3 0.3 0.3]);
    cb = colorbar(ax4); ylabel(cb, 'Agua Fresca (m3/t)');
    plot(ax4, r140.AS(r140.best_idx), r140.MARG(r140.best_idx), 'p', 'MarkerSize', 16, ...
         'MarkerFaceColor', [1 0.85 0], 'MarkerEdgeColor', 'k', 'LineWidth', 1.5);
    xline(ax4, 13, 'g--', '13 ppm (Grado 1)', 'LineWidth', 1.4);
    yline(ax4, 0,  'r--', 'Punto Equilibrio ($0/t)', 'LineWidth', 1.2);
    xlabel(ax4, 'Arsenico en Biochar (ppm) [Menor es Mejor]');
    ylabel(ax4, 'Margen Operativo ($/t humeda)');
    title(ax4, '4. Optimizacion Multiobjetivo de 140 Rutas (Estrella = Optima)', 'FontWeight', 'bold');
    hold(ax4, 'off');

    uicontrol(figMC, 'Style', 'edit', 'Max', 10, 'Min', 1, 'Enable', 'inactive', ...
        'Units', 'normalized', 'Position', [0.04 0.015 0.92 0.145], ...
        'BackgroundColor', [1 1 1], 'HorizontalAlignment', 'left', 'FontSize', 9.8, ...
        'String', {
            sprintf('EXPLICACION DE LAS 4 GRAFICAS MONTE CARLO | RUTA OPTIMA: %s | PLANTA: %.1f TON/DIA:', ruta_nom, RES.cap_td), ...
            sprintf('• Grafica 1 (Distribucion del VAN): Evalua 2,000 escenarios con incertidumbre en sargazo, precios y CAPEX. Probabilidad de rentabilidad (VAN > 0) = %.1f%% | Escenario pesimista P10 = $%+.0f kUSD | Mediana P50 = $%+.0f kUSD | Optimista P90 = $%+.0f kUSD.', prob_pos, p10_van, p50_van, p90_van), ...
            sprintf('• Grafica 2 (Riesgo de Arsenico): Muestra cuanto As queda en el biochar ante variaciones naturales del sargazo (162.4 +- 38 ppm). El %.1f%% de los lotes cumple Grado 1 Agricola (<=13 ppm) y el %.1f%% cumple Grado 2 Industrial (<=100 ppm).', prob_as_ag, prob_as_ind), ...
            sprintf('• Grafica 3 (Tornado de Sensibilidad): Las barras verdes aumentan el VAN y las rojas lo reducen. La variable mas critica es "%s" (r = %+.2f), seguida de "%s" (r = %+.2f), indicando donde asegurar contratos.', mc.sens_nombres{end}, mc.sens_corrs(end), mc.sens_nombres{end-1}, mc.sens_corrs(end-1)), ...
            '• Grafica 4 (140 Rutas Tecnologicas): Cada punto es una combinacion de Recoleccion x Lavado x Deshidratado. La estrella dorada ubica la ruta con mejor equilibrio entre margen economico, pureza (<13 ppm As) y bajo consumo de agua.'
        });
end

%% ========================================================================
%  CALCULO DE TODO LO QUE SE PUEDE SACAR EN CADA ETAPA (PESTANA 7)
%  ========================================================================
function S = calcularSubproductosPorEtapa(cap_td, metodo)
    switch lower(metodo)
        case 'mar',      f_arena = 0.01; f_pastos = 0.04; hum1 = 0.891;
        case 'barreras', f_arena = 0.03; f_pastos = 0.06; hum1 = 0.870;
        case 'manual',   f_arena = 0.14; f_pastos = 0.12; hum1 = 0.850;
        case 'mecanico', f_arena = 0.25; f_pastos = 0.15; hum1 = 0.800;
    end
    f_plas = 0.005;
    arena_t   = 1000 * f_arena;
    pastos_t  = 1000 * f_pastos;
    plas_t    = 1000 * f_plas;
    sarg_hum_t = 1000 - arena_t - pastos_t - plas_t;
    sarg_sec_t = sarg_hum_t * (1 - hum1);

    licor_t = sarg_hum_t * 0.34;
    alginato_t = sarg_sec_t * 0.11;

    masa_579 = sarg_sec_t / (1 - 0.579);
    masa_181 = sarg_sec_t / (1 - 0.181);
    agua_solar_t = max(0, masa_579 - masa_181);

    biochar_t = sarg_sec_t * 0.52;
    biooil_t  = sarg_sec_t * 0.25;
    syngas_t  = sarg_sec_t * 0.23;

    agua_pirol_t = (masa_181 - sarg_sec_t) * 0.72;
    vinagre_t    = (masa_181 - sarg_sec_t) * 0.28;

    S.arena_pastos_kgd    = (arena_t + pastos_t) * cap_td;
    S.plasticos_kgd       = plas_t * cap_td;
    S.licor_prensa_Ld     = licor_t * cap_td;
    S.alginato_kgd        = alginato_t * cap_td;
    S.agua_cond_solar_Ld  = agua_solar_t * cap_td;
    S.biochar_kgd         = biochar_t * cap_td;
    S.biooil_kgd          = biooil_t * cap_td;
    S.syngas_kgd          = syngas_t * cap_td;
    S.agua_cond_pirol_Ld  = agua_pirol_t * cap_td;
    S.vinagre_madera_Ld   = vinagre_t * cap_td;

    S.tabla = {
        '1. Recepcion y Cribado', 'Arena + Pastos Marinos + Microplasticos (90% micro, PE/PP)', ...
        sprintf('%.1f kg arena | %.1f kg plas/t', arena_t+pastos_t, plas_t), ...
        sprintf('%.0f kg/d | %.1f kg/d plas', S.arena_pastos_kgd, S.plasticos_kgd), ...
        'Restauracion dunas, composta pastos y reciclaje/RDF plasticos';

        '2. Prensado Tornillo', 'Licor Celular Prensado (Potasio K, Manitol, Polifenoles)', ...
        sprintf('%.0f L licor/t', licor_t), ...
        sprintf('%s L/dia', formatMiles(S.licor_prensa_Ld)), ...
        'Bioestimulante foliar agricola (previa remocion de sales/As)';

        '3. Lavado / Extraccion', 'Alginato de Sodio + Fucoidanos + Precipitado As/Sales', ...
        sprintf('%.1f kg alginato/t', alginato_t), ...
        sprintf('%.0f kg/dia alginato', S.alginato_kgd), ...
        'Hidrocoloides industria alimentaria/cosmetica; As estabilizado';

        '4. Secado Solar (36h)', 'Agua Evaporada Condensada (Destilado Solar Limpio)', ...
        sprintf('%.0f L agua/t', agua_solar_t), ...
        sprintf('%s L/dia agua limpia', formatMiles(S.agua_cond_solar_Ld)), ...
        'Recirculacion a tanques de lavado (cero agua de red) o riego';

        '5. Pirolisis (500 C)', 'Biochar Solido + Bio-Oil Crudo + Syngas (H2/CO/CH4)', ...
        sprintf('%.1f kg char | %.1f kg oil/t', biochar_t, biooil_t), ...
        sprintf('%.0f kg/d char | %.0f kg/d oil', S.biochar_kgd, S.biooil_kgd), ...
        'Mejorador suelos/CDR, combustible liquido y energia electrica';

        '6. Condensador y Scrubber', 'Vinagre de Madera (Ac. Pirolenoso) + Agua Pirolitica + Sales', ...
        sprintf('%.1f L vinagre | %.1f L H2O/t', vinagre_t, agua_pirol_t), ...
        sprintf('%.0f L/d vinagre | %.0f L/d H2O', S.vinagre_madera_Ld, S.agua_cond_pirol_Ld), ...
        'Bioplaguicida/fungicida organico y neutralizacion de gases H2S'
    };

    S.fichas = {
        {
            'ETAPA 1 — RECEPCION Y CRIBADO FISICO (TROMMEL Y SEPARACION POR DENSIDAD):', ...
            sprintf('• Salidas del lote (%.2f t/d): %.0f kg/d de arena/pastos marinos y %.1f kg/d de plasticos atrapados.', cap_td, S.arena_pastos_kgd, S.plasticos_kgd), ...
            '• Composicion de plasticos (Osorio-Ruiz et al., 2024): 90% microplasticos (<5 mm), 9% mesoplasticos y 1% macroplasticos; predominan Polietileno (PE, 47%) y Polipropileno (PP, 41%).', ...
            '• Aprovechamiento: La arena limpia regresa a la playa; los pastos marinos se compostan; los plasticos PE/PP se destinan a reciclaje mecanico o combustible derivado de residuos (RDF).'
        }, ...
        {
            'ETAPA 2 — PRENSADO MECANICO DE TORNILLO (EXTRACCION DE LICOR INTRACELULAR):', ...
            sprintf('• Salida del lote (%.2f t/d): %s Litros/dia de jugo celular prensado (reduce humedad de ~87%% a ~68%%).', cap_td, formatMiles(S.licor_prensa_Ld)), ...
            '• Que contiene: Alto contenido en Potasio (K), Manitol, laminarinas, polifenoles antioxidantes y fitohormonas naturales (auxinas y citoquininas).', ...
            '• Aprovechamiento: Tras nanofiltracion o intercambio ionico para retirar cloruros (NaCl) y arsenico soluble, se comercializa como bioestimulante liquido agricola de alto margen.'
        }, ...
        {
            'ETAPA 3 — LAVADO QUIMICO Y EXTRACCION SECUENCIAL (BIORREFINERIA):', ...
            sprintf('• Salida potencial (%.2f t/d): %.0f kg/dia de Alginato de Sodio y Fucoidanos (10-12%% de la biomasa seca).', cap_td, S.alginato_kgd), ...
            '• Subproducto mineral: El efluente acido/quelante concentra hasta el 88% del arsenico y 96% de sales; al neutralizar con sales ferricas precipita arseniato ferrico insoluble seguro.', ...
            '• Aprovechamiento: El alginato se usa en textiles, farmacia y agricultura; extraerlo antes de la pirolisis deja un bagazo limpio ideal para producir Biochar Grado 1.'
        }, ...
        {
            'ETAPA 4 — CENTRIFUGACION Y SECADO SOLAR TUNEL (36 HORAS):', ...
            sprintf('• Salida del lote (%.2f t/d): %s Litros/dia de agua evaporada condensable al bajar la humedad de 57.9%% a 18.1%% (Sanabria-Perez et al., 2026).', cap_td, formatMiles(S.agua_cond_solar_Ld)), ...
            '• Calidad del condensado: Al provenir de evaporacion solar a baja temperatura (45-65 C), el agua condensada en cubierta esta libre de sales y metales pesados.', ...
            '• Aprovechamiento: Reutilizacion directa en los tanques de lavado de la Etapa 3, logrando autosuficiencia hidrica en zonas costeras con estres de agua.'
        }, ...
        {
            'ETAPA 5 — REACTOR DE PIROLISIS CONTINUA (500 C EN AUSENCIA DE OXIGENO):', ...
            sprintf('• Salidas del lote (%.2f t/d): %.0f kg/dia de Biochar + %.0f kg/dia de Bio-Oil crudo + %.0f kg/dia de Syngas.', cap_td, S.biochar_kgd, S.biooil_kgd, S.syngas_kgd), ...
            '• Biochar (carbono fijo 65-72%): Enmienda agricola regenerativa (si As <= 13 ppm), adsorbente de contaminantes o aditivo para concreto/bloques ecologicos + Creditos de Carbono (CDR).', ...
            '• Bio-Oil y Syngas: El syngas (H2, CO, CH4) alimenta los quemadores del reactor (autosuficiencia termica) y el excedente mueve un motogenerador electrico; el bio-oil sirve como biocombustible industrial.'
        }, ...
        {
            'ETAPA 6 — CONDENSACION FRACCIONADA Y SCRUBBER DE GASES:', ...
            sprintf('• Salidas del lote (%.2f t/d): %.0f L/dia de Vinagre de Madera (acido pirolenoso) y %.0f L/dia de agua condensada pirolitica.', cap_td, S.vinagre_madera_Ld, S.agua_cond_pirol_Ld), ...
            '• Composicion: Acido acetico, fenoles, cetonas y compuestos organicos volatiles condensados entre 80 C y 150 C, mas sales neutralizadas en el scrubber (captura de H2S y trazas volatiles).', ...
            '• Aprovechamiento: El vinagre de madera diluido (1:200) se vende como biofungicida, enraizante y repelente organico de plagas en viveros y agricultura.'
        }
    };
end

%% ========================================================================
%  MOTOR DE EVALUACION DE LOS 6 MODELOS ECONOMICOS (INCLUYE CIRCULARIDAD)
%  ========================================================================
function M = evaluar6ModelosEconomicos(cap_td, As_ppm)
    ton_anual = cap_td * 365 * 0.68;
    sc = (cap_td / 10.0)^0.6;

    M(1).nombre     = '1. Base Industrial (Grado 2)';
    M(1).cadena_pre = 'Playa mecanica ($10/t) + Tamiz + Lavado dulce 3E ($8.5/t) + Centrifuga + Solar';
    M(1).productos  = 'Biochar Ind. ($140/t) + Tipping Fee ($22/t) | Gases autoconsumo';
    M(1).opex_t     = 10.0 + 3.8 + 8.5 + 9.2 + 3.5 + 14.0;
    As_char_1 = As_ppm * (1 - 0.32) * 2.3;
    ing_char_1 = (As_char_1 <= 100) * (0.072 * 140) + (As_char_1 > 100) * (-8.0);
    M(1).ing_t      = 22.0 + ing_char_1 + 18.0;
    M(1).capex_kusd = 460 * sc;
    M(1).flujo_detalle = sprintf('Syngas y bio-oil se queman para calentar el reactor (autosuficiencia termica). Produce 72 kg biochar/t (As = %.1f ppm).', As_char_1);

    M(2).nombre     = '2. Premium Agricola + CDR';
    M(2).cadena_pre = 'Barreras U/V ($20/t) + Prensa + Acido 2E/Quelante ($38/t) + Centrif. + Solar';
    M(2).productos  = 'Biochar Agricola Grado 1 ($380/t) + Bonos Carbono ($110/t CO2e) + Tipping';
    M(2).opex_t     = 20.0 + 6.0 + 38.0 + 9.2 + 3.5 + 16.0;
    As_char_2 = As_ppm * (1 - 0.88) * 2.3;
    precio_c2 = (As_char_2 <= 13) * 380 + (As_char_2 > 13) * 140;
    bono_cdr2 = (As_char_2 <= 13) * (0.145 * 110);
    M(2).ing_t      = 25.0 + (0.068 * precio_c2) + bono_cdr2 + 45.0;
    M(2).capex_kusd = 690 * sc;
    M(2).flujo_detalle = sprintf('Lavado acido con quelante baja As en biochar a %.1f ppm (Grado 1), habilitando venta agricola ($380/t) y creditos CDR.', As_char_2);

    M(3).nombre     = '3. Gases + Bio-Oil + Agua Cond.';
    M(3).cadena_pre = 'Barreras U/V ($20/t) + Prensa + Acido 1E ($24/t) + Centrifuga + Condensador';
    M(3).productos  = 'Biochar G2 + Electricidad Syngas + Bio-Oil ($220/t) + Agua Condensada (340 L/t)';
    M(3).opex_t     = 20.0 + 6.0 + 24.0 + 9.2 + 4.0 + 19.5;
    M(3).ing_t      = 24.0 + (0.070 * 140) + 10.6 + 7.2 + 3.4 + 44.0;
    M(3).capex_kusd = 760 * sc;
    M(3).flujo_detalle = 'Condensacion fraccionada recupera 48 kg/t de bio-oil combustible, 65 kWh/t electricos del syngas y 340 L/t de agua condensada limpia.';

    M(4).nombre     = '4. Biorrefineria Alginato+Char';
    M(4).cadena_pre = 'Mar abierto ($28/t) + Extraccion Alcalina/Acida Alginatos ($45/t) + Secado + Pirolisis';
    M(4).productos  = 'Alginato Sodio ($1,800/t) + Biochar Grado 1 ($380/t) + Agua Recirculada';
    M(4).opex_t     = 28.0 + 45.0 + 12.0 + 18.0 + 15.0;
    M(4).ing_t      = 20.0 + 22.5 + (0.065 * 380) + 72.0;
    M(4).capex_kusd = 980 * sc;
    M(4).flujo_detalle = 'Extrae alginatos y fucoidanos antes de la pirolisis; el proceso quimico arrastra el arsenico dejando un bagazo puro para biochar Grado 1.';

    M(5).nombre     = '5. Bajo CAPEX Descentralizado';
    M(5).cadena_pre = 'Playa manual ($14/t) + Tamiz simple + Lavado Mar/Dulce ($6/t) + Escurrido + Solar';
    M(5).productos  = 'Biochar Construccion/Bloques ($115/t) + Tipping Fee Municipal ($22/t)';
    M(5).opex_t     = 14.0 + 3.0 + 6.0 + 2.5 + 11.0;
    M(5).ing_t      = 22.0 + (0.075 * 115) + 16.5;
    M(5).capex_kusd = 240 * sc;
    M(5).flujo_detalle = 'Minimiza inversion inicial (sin centrifuga ni quimicos costosos). Encapsula el biochar en bloques de construccion ecologicos.';

    M(6).nombre     = '6. ECONOMIA CIRCULAR (Integral)';
    M(6).cadena_pre = 'Barreras compartidas ($16/t) + Prensa + Acido 1E/Recirc. ($20/t) + Solar 3 Pisos';
    M(6).productos  = 'Biochar G1 + CDR + Syngas/Bio-Oil + Agua Condensada (100% reuso) + Cenizas Bloques';
    M(6).opex_t     = 16.0 + 6.0 + 20.0 + 9.2 + 3.0 + 17.5;
    As_char_6 = As_ppm * (1 - 0.85) * 2.3;
    precio_c6 = (As_char_6 <= 15) * 360 + (As_char_6 > 15) * 180;
    M(6).ing_t      = 28.0 + (0.070 * precio_c6) + 16.0 + 17.8 + 8.5 + 24.0;
    M(6).capex_kusd = 740 * sc;
    M(6).flujo_detalle = ['Cierra 4 ciclos: (1) Agua condensada del secador/pirolisis alimenta el lavado (cero agua de red); ' ...
                          '(2) Syngas + bio-oil cubren 100% energia y venden excedente; (3) Biochar + CDR regeneran suelos agricolas; ' ...
                          '(4) Precipitado mineral y rechazos se estabilizan en adoquines ecologicos.'];

    for k = 1:6
        M(k).margen_t = M(k).ing_t - M(k).opex_t;
        capex_usd = M(k).capex_kusd * 1000;
        ebitda_anual = M(k).margen_t * ton_anual - (45000 + 0.05 * capex_usd);
        dep = capex_usd / 10;
        flujo_neto = ebitda_anual - max(0, ebitda_anual - dep) * 0.30;

        rampa = [0.75, 0.90, ones(1,8)];
        CF = [-capex_usd, flujo_neto * rampa];
        t_vec = 0:10;
        van = sum(CF ./ ((1.12).^t_vec));
        M(k).van_kusd = van / 1000;

        if flujo_neto <= 0
            M(k).tir_pct = 0.0;
            M(k).payback_yr = 99.0;
        else
            M(k).payback_yr = capex_usd / flujo_neto;
            tasas = -0.10:0.005:0.80;
            vans_t = arrayfun(@(r) sum(CF ./ ((1+r).^t_vec)), tasas);
            [~, idx_z] = min(abs(vans_t));
            M(k).tir_pct = max(0, tasas(idx_z) * 100);
        end
    end
end

%% ========================================================================
%  BASE DE DATOS DE MAQUINARIA Y ESCALAMIENTO DE COSTOS (USD)
%  ========================================================================
function [maq, total_usd, total_kw] = obtenerMaquinariaYCostos(cap_td)
    factor = max(0.35, (cap_td / 5.0)^0.6);

    maq(1) = struct('nombre','Banda Transportadora y Tolva Recepcion','corto','1. Banda/Tolva', ...
                    'material','Acero Inox 304 + Banda PVC sanitaria','kw',3.5*factor,'capacidad',sprintf('%.1f t/h',cap_td/8),'costo_usd',14500*factor);
    maq(2) = struct('nombre','Criba Rotatoria Trommel (Arena/Plastico)','corto','2. Trommel Criba', ...
                    'material','Malla Inox 316L (luz 3 mm)','kw',5.5*factor,'capacidad',sprintf('%.1f t/h',cap_td/8),'costo_usd',22000*factor);
    maq(3) = struct('nombre','Prensa Deshidratadora de Tornillo','corto','3. Prensa Tornillo', ...
                    'material','Acero Inox 316L reforzado','kw',11.0*factor,'capacidad',sprintf('%.1f t/h',cap_td/8),'costo_usd',38000*factor);
    maq(4) = struct('nombre','Tanques Lixiviacion Acida As (2 Etapas)','corto','4. Tanques Acido As', ...
                    'material','HDPE / FRP anticorrosivo + agitador','kw',6.0*factor,'capacidad',sprintf('%.1f m3',cap_td*1.8),'costo_usd',32000*factor);
    maq(5) = struct('nombre','Centrifuga Decantadora Horizontal','corto','5. Centrifuga Decant.', ...
                    'material','Acero Inox Duplex 2205 (3,000 G)','kw',18.5*factor,'capacidad',sprintf('%.1f m3/h',cap_td/6),'costo_usd',68000*factor);
    maq(6) = struct('nombre','Secador Solar Tunel Multinivel (3 Pisos)','corto','6. Secador Solar 3P', ...
                    'material','Policarbonato UV + charolas aluminio','kw',4.0*factor,'capacidad',sprintf('%.0f m2 huella',max(25,cap_td*14)),'costo_usd',26000*factor);
    maq(7) = struct('nombre','Reactor Pirolisis Rotatorio Continuo (500 C)','corto','7. Reactor Pirolisis', ...
                    'material','Acero Refractario 310S + aislante','kw',22.0*factor,'capacidad',sprintf('%.0f kg/h seco',cap_td*1000*0.22/16),'costo_usd',145000*factor);
    maq(8) = struct('nombre','Condensador Bio-Oil + Scrubber Gases (H2S/As)','corto','8. Scrubber Gases', ...
                    'material','Inox 316L + torre empacada sosa/carbon','kw',7.5*factor,'capacidad',sprintf('%.0f Nm3/h',cap_td*180),'costo_usd',34000*factor);

    total_usd = sum([maq.costo_usd]);
    total_kw  = sum([maq.kw]);
end

%% ========================================================================
%  MODELADO 3D INDIVIDUAL DE CADA MAQUINA (8 EQUIPOS DETALLADOS)
%  ========================================================================
function abrirModelado3D_Maquinas(cap_td)
    if nargin < 1 || isempty(cap_td), cap_td = 5.0; end
    [maq, total_usd, ~] = obtenerMaquinariaYCostos(cap_td);

    figM = figure('Name', sprintf('PyroCell - Modelado 3D Individual de las 8 Maquinas (%.2f Ton/dia | CAPEX: $%s USD)', cap_td, formatMiles(total_usd)), ...
                  'Color', [0.95 0.96 0.98], 'Position', [25 25 1400 780]);

    for idx = 1:8
        ax = subplot(2, 4, idx, 'Parent', figM);
        hold(ax, 'on'); grid(ax, 'on'); axis(ax, 'equal');

        switch idx
            case 1
                dibujar_caja3d(ax, [0 0 0], [1.6 1.6 1.4], [0.25 0.60 0.35], 0.9, '');
                patch(ax, [1.4 4.8 4.8 1.4], [0.4 0.4 1.2 1.2], [0.8 2.4 2.4 0.8], [0.2 0.2 0.22], 'EdgeColor', 'k');
                dibujar_cilindro3d(ax, [1.4 0.4 0.7], 0.18, 0.8, 'y', [0.6 0.6 0.65], '');
                dibujar_cilindro3d(ax, [4.8 0.4 2.3], 0.18, 0.8, 'y', [0.6 0.6 0.65], '');
                plot3(ax, [3.2 3.2], [0.4 0.4], [0 1.6], 'k-', 'LineWidth', 2.5);
                plot3(ax, [3.2 3.2], [1.2 1.2], [0 1.6], 'k-', 'LineWidth', 2.5);
            case 2
                dibujar_caja3d(ax, [0.5 0.2 0], [3.2 1.6 1.0], [0.75 0.68 0.45], 0.5, '');
                dibujar_cilindro3d(ax, [0.4 1.0 1.5], 0.65, 3.4, 'y', [0.55 0.60 0.65], '');
                dibujar_caja3d(ax, [0.1 0.6 1.2], [0.5 0.8 0.9], [0.2 0.55 0.35], 0.95, '');
            case 3
                dibujar_caja3d(ax, [0.2 0.4 0.4], [0.9 0.9 0.9], [0.75 0.25 0.20], 0.95, '');
                dibujar_cilindro3d(ax, [1.1 0.85 0.85], 0.42, 2.8, 'y', [0.68 0.72 0.76], '');
                dibujar_caja3d(ax, [1.1 0.5 1.25], [0.8 0.7 0.7], [0.25 0.60 0.35], 0.95, '');
                dibujar_caja3d(ax, [1.4 0.45 0], [2.2 0.8 0.4], [0.15 0.55 0.80], 0.85, '');
            case 4
                dibujar_cilindro3d(ax, [1.0 1.0 0], 0.75, 2.2, 'z', [0.15 0.52 0.80], '');
                dibujar_cilindro3d(ax, [2.8 1.0 0], 0.75, 2.2, 'z', [0.20 0.62 0.85], '');
                dibujar_caja3d(ax, [0.8 0.8 2.2], [0.4 0.4 0.45], [0.2 0.2 0.2], 1.0, '');
                dibujar_caja3d(ax, [2.6 0.8 2.2], [0.4 0.4 0.45], [0.2 0.2 0.2], 1.0, '');
                plot3(ax, [1.0 2.8], [1.0 1.0], [1.8 1.8], 'r-', 'LineWidth', 3);
            case 5
                dibujar_caja3d(ax, [0.3 0.3 0], [3.6 1.4 0.5], [0.30 0.32 0.35], 1.0, '');
                dibujar_cilindro3d(ax, [0.8 1.0 0.95], 0.48, 2.6, 'y', [0.85 0.55 0.15], '');
                dibujar_caja3d(ax, [0.3 0.6 0.6], [0.6 0.8 0.8], [0.2 0.25 0.35], 1.0, '');
            case 6
                for niv = 0:2
                    dibujar_caja3d(ax, [0.3 0.3 0.4 + niv*0.65], [3.4 2.0 0.12], [0.85 0.68 0.20], 0.95, '');
                end
                dibujar_caja3d(ax, [0.2 0.2 0], [3.6 2.2 2.4], [0.95 0.92 0.60], 0.25, '');
                dibujar_cilindro3d(ax, [3.8 1.3 1.2], 0.35, 0.3, 'y', [0.3 0.3 0.3], '');
            case 7
                dibujar_caja3d(ax, [0.8 0.3 0.3], [2.6 1.6 1.6], [0.78 0.24 0.20], 0.92, '');
                dibujar_cilindro3d(ax, [0.3 1.1 1.1], 0.45, 3.6, 'y', [0.45 0.45 0.48], '');
                dibujar_caja3d(ax, [3.3 0.7 0], [0.7 0.8 0.9], [0.18 0.20 0.22], 1.0, '');
            case 8
                dibujar_cilindro3d(ax, [0.9 1.0 0], 0.55, 2.2, 'z', [0.35 0.38 0.42], '');
                dibujar_cilindro3d(ax, [2.4 1.0 0], 0.50, 3.4, 'z', [0.20 0.62 0.58], '');
                plot3(ax, [0.9 2.4], [1.0 1.0], [2.1 2.1], 'r-', 'LineWidth', 3);
        end

        view(ax, -35, 25); camlight(ax, 'headlight'); lighting(ax, 'gouraud');
        axis(ax, 'off');
        title(ax, {sprintf('M-0%d: %s', idx, maq(idx).corto), ...
                   sprintf('Costo: $%s USD | %.1f kW', formatMiles(maq(idx).costo_usd), maq(idx).kw)}, ...
              'FontSize', 9.5, 'FontWeight', 'bold', 'Color', [0.1 0.2 0.35]);
        hold(ax, 'off');
    end

    sgtitle(sprintf('INGENIERIA DE MAQUINARIA PYROCELL (%.2f Ton/dia) | INVERSION TOTAL EQUIPOS: $%s USD (Rotar 360° con Mouse)', ...
            cap_td, formatMiles(total_usd)), 'FontSize', 12, 'FontWeight', 'bold', 'Color', [0.65 0.12 0.15]);
    rotate3d(figM, 'on');
end

function s = formatMiles(val)
    s = regexprep(sprintf('%.0f', val), '(\d)(?=(\d{3})+$)', '$1,');
end

%% ========================================================================
%  PLANTA 3D POR SECCIONES (HORIZONTAL VS TORRE VERTICAL)
%  ========================================================================
function abrirPlanta3D_Secciones_Vertical()
    fig3d = figure('Name', 'PyroCell 3D - Arquitectura por Secciones: Horizontal vs. Vertical Compacta', ...
                   'Color', [0.95 0.96 0.98], 'Position', [40 40 1360 740]);

    axH = subplot(1, 2, 1, 'Parent', fig3d);
    hold(axH, 'on'); grid(axH, 'on'); axis(axH, 'equal');
    dibujar_caja3d(axH, [0, 0, -0.3], [28, 15, 0.3], [0.78 0.80 0.82], 1.0, '');
    plot3(axH, [0 28 28 0 0], [0 0 15 15 0], [0.05 0.05 0.05 0.05 0.05], 'k--', 'LineWidth', 1.5);
    dibujar_caja3d(axH, [1.5, 2.0, 0], [4.0, 4.5, 1.8], [0.25 0.62 0.32], 0.95, 'SEC 1: Recoleccion');
    dibujar_cilindro3d(axH, [8.0, 3.2, 0], 1.0, 3.0, 'z', [0.15 0.55 0.82], 'SEC 2A: Lavado As');
    dibujar_caja3d(axH, [10.2, 2.2, 0], [3.5, 2.2, 1.8], [0.20 0.65 0.88], 0.95, 'SEC 2B: Prensa/Centrif.');
    dibujar_caja3d(axH, [15.5, 1.5, 0], [6.5, 6.0, 2.5], [0.92 0.75 0.20], 0.45, 'SEC 3: Secado Solar');
    dibujar_cilindro3d(axH, [24.5, 4.5, 0], 1.3, 4.8, 'z', [0.80 0.22 0.20], 'SEC 4: Pirolisis 500C');
    dibujar_cilindro3d(axH, [20.0, 11.5, 0], 1.2, 3.6, 'z', [0.20 0.22 0.25], 'SEC 5: Silo Biochar');
    view(axH, -35, 30); camlight(axH, 'headlight'); lighting(axH, 'gouraud');
    title(axH, {'A) DISPOSICION HORIZONTAL TRADICIONAL', 'Huella: 420 m² (28m x 15m)'}, 'FontSize', 11, 'FontWeight', 'bold');

    axV = subplot(1, 2, 2, 'Parent', fig3d);
    hold(axV, 'on'); grid(axV, 'on'); axis(axV, 'equal');
    dibujar_caja3d(axV, [0, 0, -0.3], [15, 9, 0.3], [0.75 0.85 0.78], 1.0, '');
    pilares = [3.5 1.5; 11.5 1.5; 3.5 7.5; 11.5 7.5];
    for kp = 1:4, plot3(axV, [pilares(kp,1) pilares(kp,1)], [pilares(kp,2) pilares(kp,2)], [0 12.2], 'k-', 'LineWidth', 3); end
    dibujar_caja3d(axV, [0.8, 2.0, 0], [2.4, 4.5, 1.8], [0.25 0.62 0.32], 0.95, 'SEC 1: Recepcion');
    dibujar_caja3d(axV, [3.3, 3.8, 0], [0.8, 0.8, 12.2], [0.45 0.48 0.52], 0.95, 'Elevador');
    dibujar_caja3d(axV, [3.8, 1.8, 9.25], [7.4, 5.4, 2.6], [0.95 0.80 0.20], 0.45, 'SEC 3 (Nivel 3): Secador Solar');
    dibujar_cilindro3d(axV, [5.5, 4.5, 6.05], 1.0, 2.4, 'z', [0.15 0.55 0.82], 'SEC 2 (Nivel 2): Lavado As');
    dibujar_cilindro3d(axV, [7.5, 4.5, 2.85], 1.25, 2.8, 'z', [0.80 0.22 0.20], 'SEC 4 (Nivel 1): Pirolisis');
    dibujar_cilindro3d(axV, [7.5, 4.5, 0], 1.2, 2.4, 'z', [0.18 0.20 0.22], 'SEC 5 (Nivel 0): Silo Biochar');
    view(axV, -38, 24); camlight(axV, 'headlight'); lighting(axV, 'gouraud');
    title(axV, {'B) TORRE VERTICAL POR GRAVEDAD (-68% ESPACIO)', 'Huella: 135 m² (15m x 9m)'}, 'FontSize', 11, 'FontWeight', 'bold', 'Color', [0.1 0.48 0.25]);
    rotate3d(fig3d, 'on');
end

%% ========================================================================
%  VISTA 3D COSTERA
%  ========================================================================
function abrirVista3D()
    fig3d = figure('Name', 'PyroCell - Modelo 3D Costero, Barrera en V y Planta Integrada', ...
                   'Color', [0.85 0.93 0.98], 'Position', [100 80 1180 680]);
    ax = axes('Parent', fig3d); hold(ax, 'on'); grid(ax, 'on'); axis(ax, 'equal');
    [Xmar, Ymar] = meshgrid(0:1:26, 0:1:50);
    Zmar = 0.22 * sin(0.45*Xmar + 0.2*Ymar) .* cos(0.15*Ymar);
    Cmar = zeros([size(Zmar), 3]); t_prof = min(max((26 - Xmar)/26, 0), 1);
    Cmar(:,:,1) = 0.05 + 0.15*(1 - t_prof); Cmar(:,:,2) = 0.45 + 0.35*(1 - t_prof); Cmar(:,:,3) = 0.72 + 0.18*(1 - t_prof);
    surf(ax, Xmar, Ymar, Zmar, Cmar, 'EdgeColor', 'none', 'FaceAlpha', 0.88);
    y_esp = 0:0.5:50; plot3(ax, 25.5 + 0.3*sin(y_esp), y_esp, 0.15*ones(size(y_esp)), 'w-', 'LineWidth', 2.5);
    plot3(ax, [20, 12, 20], [12, 25, 38], [0.45, 0.45, 0.45], '-o', 'LineWidth', 5.5, 'Color', [0.98 0.45 0.05], 'MarkerFaceColor', [1 0.85 0]);
    dibujar_caja3d(ax, [9.5, 23.2, 0.1], [3.2, 3.6, 0.9], [0.95 0.95 0.95], 1.0, 'Barco Sargacero');
    [Xplaya, Yplaya] = meshgrid(26:1:38, 0:1:50);
    surf(ax, Xplaya, Yplaya, (Xplaya - 26)*0.18, 'FaceColor', [0.96 0.92 0.80], 'EdgeColor', 'none');
    z_base = 2.16; [Xtierra, Ytierra] = meshgrid(38:2:66, 0:2:50);
    surf(ax, Xtierra, Ytierra, z_base*ones(size(Xtierra)), 'FaceColor', [0.76 0.82 0.72], 'EdgeColor', 'none');
    dibujar_caja3d(ax, [43, 8, z_base+0.25], [7, 8, 2.8], [0.35 0.58 0.35], 0.95, '1. Recepcion');
    dibujar_cilindro3d(ax, [45.0, 21, z_base+0.25], 1.4, 3.8, 'z', [0.12 0.52 0.78], '2. Lavado As');
    dibujar_caja3d(ax, [42.8, 26.8, z_base+0.25], [8.4, 9.4, 4.0], [0.98 0.92 0.55], 0.28, '3. Secador Solar');
    dibujar_cilindro3d(ax, [56, 20, z_base+0.25], 1.8, 5.8, 'z', [0.78 0.22 0.18], '4. Pirolisis');
    view(ax, -42, 26); camlight(ax, 'headlight'); lighting(ax, 'gouraud');
    title(ax, 'VISTA COSTERA INTEGRADA 3D: BARRERA EN V Y PLANTA PYROCELL', 'FontSize', 12, 'FontWeight', 'bold');
    hold(ax, 'off'); rotate3d(fig3d, 'on');
end

%% ========================================================================
%  MOTOR DE CALCULO RAPIDO, ANIMACION Y MODELO COMBINATORIO
%  ========================================================================
function results = motorSimulacion(params)
    M0 = params.masa_inicial_kg;
    switch lower(params.metodo_recoleccion)
        case 'mar',      frac_arena = 0.01; frac_bio_contam = 0.04; humedad_etapa1 = 0.891;
        case 'barreras', frac_arena = 0.03; frac_bio_contam = 0.06; humedad_etapa1 = 0.870;
        case 'manual',   frac_arena = 0.14; frac_bio_contam = 0.12; humedad_etapa1 = 0.850;
        case 'mecanico', frac_arena = 0.25; frac_bio_contam = 0.15; humedad_etapa1 = 0.800;
    end
    frac_plastico_total = 0.005;
    masa_arena = M0 * frac_arena; masa_plastico = M0 * frac_plastico_total;
    masa_bio_no_sargazo = M0 * frac_bio_contam;
    masa_sargazo_humedo = M0 - (masa_arena + masa_plastico + masa_bio_no_sargazo);

    if params.aplicar_lavado_solar
        humedades = [humedad_etapa1, 0.680, 0.579, 0.380, 0.181];
        results.quimica.proteina_pct = 5.47; results.quimica.fibra_cruda_pct = 20.0; results.quimica.cenizas_pct = 24.0;
    else
        humedades = [humedad_etapa1, 0.680, 0.579, 0.450, 0.350];
        results.quimica.proteina_pct = 8.30; results.quimica.fibra_cruda_pct = 22.0; results.quimica.cenizas_pct = 31.0;
    end
    results.quimica.lipidos_pct = 3.2;
    masa_seca_sargazo = masa_sargazo_humedo * (1 - humedad_etapa1);
    masas_etapas      = masa_seca_sargazo ./ (1 - humedades);

    results.balance.M0_kg = M0; results.balance.arena_kg = masa_arena;
    results.balance.plastico_kg = masa_plastico; results.balance.bio_ajena_kg = masa_bio_no_sargazo;
    results.balance.sargazo_seco_puro_kg = masa_seca_sargazo;
    results.balance.humedades_pct = humedades * 100;
    results.balance.masas_etapas_kg = masas_etapas;
    results.balance.feedstock_final_kg = masas_etapas(end);
    results.toxicologia.As_biomasa_ppm           = params.arsenico_ppm;
    results.toxicologia.As_biochar_sin_lavar_ppm = params.arsenico_ppm * 2.3;
    results.toxicologia.As_biochar_acido_ppm     = params.arsenico_ppm * (1 - 0.88) * 2.3;
end

function simulacion_limpieza_sargazo_espacio(toneladas_in)
    if nargin < 1 || isempty(toneladas_in), toneladas = 1.0; else, toneladas = toneladas_in; end
    t_max = 30; dt = 0.25; t = 0:dt:t_max; N = length(t);
    datos_base = [12.0, 0, 4.5, 88, 15, 10; 38.0, 4500, 12.0, 92, 94, 35; 65.0, 5000, 15.0, 95, 97, 88; 21.0, 650, 7.5, 94, 86, 42];
    area_m2 = [9.9, 43.2, 54.6, 16.9] * (toneladas ^ 0.72);
    costo_total = datos_base(:,1) * toneladas;

    fig = figure('Name', sprintf('Limpieza de Sargazo: Costo, Agua y Espacio (%.2f Ton)', toneladas), ...
                 'Color', [0.08 0.09 0.11], 'Position', [40, 40, 1100, 550]);
    ax_barras = axes('Position', [0.08, 0.15, 0.85, 0.72]);
    set(ax_barras, 'Color', [0.13 0.14 0.17], 'XColor', 'w', 'YColor', 'w'); hold on; grid on;
    categorias = categorical({'1. Tamiz Seco', '2. Inmersion', '3. Acido As', '4. Hibrido'});
    b_plot = bar(categorias, zeros(4, 2));
    b_plot(1).FaceColor = [0.3 0.8 1.0]; b_plot(2).FaceColor = [0.9 0.35 0.35];
    ylim([0 110]); ylabel('Remocion Impurezas (%)', 'Color', 'w');
    title(sprintf('SIMULACION LIMPIEZA (%.2f TON) | Hibrido: %.1f m2, $%.0f USD', toneladas, area_m2(4), costo_total(4)), 'Color', 'w');
    for i = 1:N
        if ~isvalid(fig), break; end
        avance = i / N;
        b_plot(1).YData = datos_base(:,5) * avance; b_plot(2).YData = datos_base(:,6) * avance;
        drawnow; pause(0.02);
    end
end

function dibujar_caja3d(ax, orig, dim, col, alfa, etiqueta)
    x = [0 1 1 0 0 1 1 0]*dim(1) + orig(1); y = [0 0 1 1 0 0 1 1]*dim(2) + orig(2); z = [0 0 0 0 1 1 1 1]*dim(3) + orig(3);
    caras = [1 2 3 4; 5 6 7 8; 1 2 6 5; 2 3 7 6; 3 4 8 7; 4 1 5 8];
    patch(ax, 'Vertices',[x(:) y(:) z(:)], 'Faces',caras, 'FaceColor',col, 'FaceAlpha',alfa, 'EdgeColor',[0.2 0.2 0.2], 'LineWidth',0.8);
    if ~isempty(etiqueta)
        text(ax, orig(1)+dim(1)/2, orig(2)+dim(2)/2, orig(3)+dim(3)+0.35, etiqueta, 'HorizontalAlignment','center','FontSize',8,'FontWeight','bold');
    end
end

function dibujar_cilindro3d(ax, base, r, h, eje, col, etiqueta)
    [X,Y,Z] = cylinder(r, 24);
    if strcmp(eje,'z')
        X = X + base(1); Y = Y + base(2); Z = Z*h + base(3);
        tx = base(1); ty = base(2); tz = base(3) + h + 0.4;
    else
        Z_tmp = Y + base(3); Y = Z*h + base(2); X = X + base(1); Z = Z_tmp;
        tx = base(1); ty = base(2) + h/2; tz = base(3) + r + 0.4;
    end
    surf(ax, X, Y, Z, 'FaceColor',col, 'EdgeColor','none', 'FaceAlpha',0.95);
    if strcmp(eje,'z'), patch(ax, X(2,:), Y(2,:), Z(2,:), col*0.85, 'EdgeColor','k'); end
    if ~isempty(etiqueta)
        text(ax, tx, ty, tz, etiqueta, 'HorizontalAlignment','center','FontSize',8,'FontWeight','bold');
    end
end

function P = parametros()
    P.T_op = 500; P.F.moist = 0.891; P.F.ash_dry = 0.27; P.F.salt_share = 0.42;
    P.F.As_ppm = 162.4; P.F.met_ppm = 65.0; P.F.salt_dissolved = 0.82; P.F.As_soluble = 0.22;
    P.moist_wash = 0.885; P.moist_target = 0.181;
    P.pre = struct('e_sand',0.45,'e_plastic',0.95,'cost',3.0,'kWh',1.5,'leachate_treat',0.8);
    P.C = [ mkC('Mar abierto',0.01,0.05,0.002,28,6,250000,'Mar'); mkC('Barreras',0.02,0.07,0.003,20,5,400000,'Barreras'); mkC('Manual',0.15,0.105,0.005,14,0.5,20000,'Manual'); mkC('Mecanica',0.28,0.10,0.005,10,2.5,150000,'Mecanica') ];
    P.W = [ mkW('Sin lavado',0,0,0,0,0,0,0,0,0,0,0,0,0,'SinLav'); mkW('Dulce 1E',5,0,0,0.7,0.85,0.15,0.2,0.3,0.03,2,3,1.2,1,'Dulce1'); mkW('Contra 3E',3,0,0.5,0.85,0.92,0.25,0.3,0.4,0.04,4,5,1.2,1.6,'Contra3'); mkW('Mar+Dulce',1.5,6,0,0.8,0.8,0.1,0.12,0.3,0.02,3,4,1,1.2,'Mar+Dulce'); mkW('Acido 1E',6,0,0.3,0.8,0.93,0.68,0.72,0.3,0.12,16,4,3.5,1.8,'Acido1'); mkW('Termico',4,0,0.3,0.8,0.95,0.35,0.35,0.3,0.08,5,45,1.2,1.7,'Termico'); mkW('Acido 2E',8,0,0.5,0.85,0.96,0.88,0.88,0.35,0.18,24,8,3.5,2.4,'Acido2') ];
    P.D = [ mkD('Gravedad',0.8,0.995,0.3,1,15000,'Gravedad'); mkD('Tornillo',0.7,0.985,6,3,70000,'Tornillo'); mkD('Decanter',0.62,0.97,18,6,180000,'Decanter'); mkD('Canasta',0.65,0.98,12,5,90000,'Canasta'); mkD('Prensa+Cent',0.58,0.96,24,8,240000,'Prensa+Cent') ];
    P.dry = struct('rate',5.2,'derate',0.85,'niveles',3,'cost',1.8,'capex_m2',85);
    py.T = [300 400 500 600 700 800]; py.char_daf = [0.55 0.41 0.34 0.29 0.26 0.24]; py.gas_daf = [0.10 0.20 0.28 0.35 0.41 0.46];
    py.C_char = [0.56 0.64 0.72 0.77 0.81 0.84]; py.PF = [0.45 0.58 0.72 0.78 0.83 0.87];
    py.cp = 1.6; py.dH = 350; py.eta_heat = 0.72; py.LHV_gas = 8.5; py.LHV_oil = 10.5; py.eta_boiler = 0.85; py.eta_el = 0.25; py.kWh_dry = 58; py.cost_dry = 38; py.hours = 7500;
    P.pyro = py;
    P.pr = struct('water',2.5,'kWh',0.14,'kWh_sell',0.08,'fuel',0.025,'disp',25,'disp_haz',120,'char1',380,'char2',140,'credit',110,'centrate_treat',1.5,'scrub_gas',2.5);
    P.credit_on = 1; P.lim = struct('As_ag',13,'As_ind',100);
    P.w = struct('margin',0.30,'clean',0.30,'water',0.15,'yield',0.15,'energy',0.10);
    P.supply_annual = 30000; P.idx = [0.35 0.35 0.45 0.90 1.40 1.80 1.90 1.90 1.70 1.00 0.60 0.45];
    P.days = [31 28 31 30 31 30 31 31 30 31 30 31]; P.avail = 0.92; P.tip = 22; P.capex_mult = 1.0;
    P.capex = struct('pre10',45000,'wash10',95000,'pyro100',320000,'civil_m2',85,'scrubber10',35000);
    P.fix = struct('salary',9500,'mgmt',65000,'lease',3.5,'qa',28000);
    P.fin = struct('life',10,'disc',0.12,'tax',0.30,'ramp',[0.65 0.85 1 1 1 1 1 1 1 1]);
end

function s = mkC(name,fs,fo,fp,cost,diesel,capex10,short), s = struct('name',name,'short',short,'f_sand',fs,'f_other',fo,'f_plastic',fp,'cost',cost,'diesel',diesel,'capex10',capex10); end
function s = mkW(name,L,sea,reuse,es,esal,eAs,emet,epl,oloss,cost,kWh,eff,cxm,short), s = struct('name',name,'short',short,'L',L,'sea_L',sea,'reuse',reuse,'e_sand',es,'e_salt',esal,'e_As',eAs,'e_met',emet,'e_plas',epl,'org_loss',oloss,'cost',cost,'kWh',kWh,'eff_cost',eff,'capex_mult',cxm); end
function s = mkD(name,moist,capture,kWh,cost,capex10,short), s = struct('name',name,'short',short,'moist',moist,'capture',capture,'kWh',kWh,'cost',cost,'capex10',capex10); end

function R = cadena(ic, iw, id, T, P)
    M = 1000; C = P.C(ic); W = P.W(iw); D = P.D(id); F = P.F; pr = P.pr; py = P.pyro;
    sand0 = M*C.f_sand; plas0 = M*C.f_plastic; bio0 = M - sand0 - plas0;
    dry0 = bio0*(1 - F.moist); ash0 = dry0*F.ash_dry; salt0 = ash0*F.salt_share; ash_ins = ash0 - salt0; org0 = dry0 - ash0;
    As0 = dry0*F.As_ppm; met0 = dry0*F.met_ppm;
    sand1 = sand0*(1 - P.pre.e_sand); plas1 = plas0*(1 - P.pre.e_plastic); rej_pre = (sand0 - sand1) + (plas0 - plas1);
    sand2 = sand1*(1 - W.e_sand); plas2 = plas1*(1 - W.e_plas); rej_wash = (sand1 - sand2) + (plas1 - plas2);
    salt1 = salt0*(1 - W.e_salt); org1 = org0*(1 - W.org_loss); As1 = As0*(1 - W.e_As); met1 = met0*(1 - W.e_met);
    dry1 = org1 + ash_ins + salt1;
    if W.L == 0 && W.sea_L == 0, mo1 = F.moist; else, mo1 = P.moist_wash; end
    water1 = dry1*mo1/(1 - mo1); fresh_m3 = W.L*(1 - W.reuse)*bio0/1000; eff_m3 = fresh_m3 + W.sea_L*bio0/1000;
    mo2 = min(D.moist, mo1); org2 = org1*D.capture;
    w2e = (org2 + ash_ins + salt1)*mo2/(1 - mo2);
    salt2 = salt1*(1 - F.salt_dissolved*(1 - min(1, w2e/water1)));
    dry2 = org2 + ash_ins + salt2; water2 = dry2*mo2/(1 - mo2); fr = max(0, 1 - water2/water1);
    As2 = As1*(1 - F.As_soluble*fr); met2 = met1*(1 - 0.05*fr);
    cent_m3 = max(0, water1 - water2)/1000;
    mt = P.moist_target; water3 = min(water2, dry2*mt/(1 - mt)); evap = water2 - water3;
    org_py = org2 + plas2;
    Y = pirolisis(org_py, ash_ins, salt2, sand2, water3, As2, met2, T, P);
    feed = org_py + ash_ins + salt2 + sand2 + water3;
    [grade, price, cred] = grado(Y.As_ppm, P);
    char_t = Y.m_char/1000; co2e_kg = Y.C_stable*44/12;
    rev_char = char_t*price; rev_cred = cred*P.credit_on*(co2e_kg/1000)*pr.credit;
    net_kWh = Y.kWh_gen - Y.kWh_use; rev_el = max(net_kWh,0)*pr.kWh_sell - max(-net_kWh,0)*pr.kWh;
    opex = C.cost + P.pre.cost + P.pre.kWh*pr.kWh + P.pre.leachate_treat + W.cost + fresh_m3*pr.water + eff_m3*W.eff_cost + W.kWh*pr.kWh + D.cost + D.kWh*pr.kWh + cent_m3*pr.centrate_treat + P.dry.cost + py.cost_dry*feed/1000 + Y.deficit*pr.fuel + pr.scrub_gas*(Y.As_gas_mg > 0) + (rej_pre + rej_wash)/1000*pr.disp + (grade == 3)*char_t*pr.disp_haz;
    rev = rev_char + rev_cred + rev_el;
    R.ic = ic; R.iw = iw; R.id = id; R.T = T; R.opex_t = opex; R.rev_t = rev; R.margin = rev - opex;
    R.rev_char = rev_char; R.rev_cred = rev_cred; R.rev_el = rev_el; R.grade = grade; R.As_char = Y.As_ppm; R.char_kg = Y.m_char; R.fresh_m3 = fresh_m3; R.kWh_tot = P.pre.kWh + W.kWh + D.kWh + Y.kWh_use; R.evap_kg = evap; R.feed_kg = feed;
end

function Y = pirolisis(org, ash_ins, salt, sand, water, As, ~, T, P)
    py = P.pyro;
    cd = min(max(interp1(py.T, py.char_daf, T, 'linear', 'extrap'), 0.05), 0.80);
    gd = min(max(interp1(py.T, py.gas_daf,  T, 'linear', 'extrap'), 0.02), 0.80);
    od = max(0, 1 - cd - gd);
    Y.m_char_org = org*cd; Y.m_gas = org*gd; Y.m_oil = org*od;
    ret_salt = 1 - 0.30*clip01((T - 450)/350); ret_As = 1 - 0.55*clip01((T - 350)/350);
    Y.m_ash_char = ash_ins + sand + salt*ret_salt; Y.m_char = Y.m_char_org + Y.m_ash_char;
    Y.As_ppm = As*ret_As/max(Y.m_char, eps); Y.As_gas_mg = As*(1 - ret_As);
    Cc = interp1(py.T, py.C_char, T, 'linear', 'extrap'); Y.C_char = Y.m_char_org*Cc;
    pf = interp1(py.T, py.PF, T, 'linear', 'extrap'); Y.C_stable = Y.C_char*min(max(pf,0),1);
    Q_org = org*(py.cp*(T - 25) + py.dH)/1000; Q_h2o = water*(2257 + 4.18*75 + 2.0*max(T - 100, 0))/1000;
    Q_ash = (ash_ins + sand + salt)*0.9*(T - 25)/1000;
    Y.Q_need = (Q_org + Q_h2o + Q_ash)/py.eta_heat; Y.E_avail = (Y.m_gas*py.LHV_gas + Y.m_oil*py.LHV_oil)*py.eta_boiler;
    Y.deficit = max(0, Y.Q_need - Y.E_avail); Y.kWh_gen = max(0, Y.E_avail - Y.Q_need)*py.eta_el/3.6;
    Y.kWh_use = py.kWh_dry*(org + ash_ins + salt + sand + water)/1000;
end

function [g, price, cred] = grado(As, P)
    if As <= P.lim.As_ag, g = 1; price = P.pr.char1; cred = 1;
    elseif As <= P.lim.As_ind, g = 2; price = P.pr.char2; cred = 0;
    else, g = 3; price = 0; cred = 0; end
end

function E = planta(R, cap_td, P, tip)
    C = P.C(R.ic); W = P.W(R.iw); D = P.D(R.id);
    d = P.days; S = P.supply_annual*P.idx/sum(P.idx.*d); cap_eff = cap_td*P.avail;
    Q = sum(min(S, cap_eff).*d); E.Q = Q;
    feed_yr = Q*R.feed_kg/1000; cap_kgh = max(10, feed_yr*1000/P.pyro.hours);
    area_dry = (cap_td*R.evap_kg/(P.dry.rate*P.dry.derate)) / P.dry.niveles;
    area_tot = 1.25*area_dry + 380 + 22*cap_td; E.area_tot = area_tot;
    sc = (cap_td/10)^0.6;
    capex = (C.capex10*sc + (P.capex.pre10 + P.capex.wash10*W.capex_mult)*sc + D.capex10*sc + area_dry*P.dry.niveles*P.dry.capex_m2 + P.capex.pyro100*(cap_kgh/100)^0.65 + P.capex.scrubber10*sc + area_tot*P.capex.civil_m2)*P.capex_mult;
    E.capex = capex;
    workers = max(4, round(4 + 0.35*cap_td));
    fixed = workers*P.fix.salary + P.fix.mgmt + 0.055*capex + area_tot*P.fix.lease + P.fix.qa;
    opex_var = Q*R.opex_t; rev_tot = Q*(tip + R.rev_char + R.rev_cred + max(0, R.rev_el));
    wc = 0.12*(opex_var + fixed); E.wc = wc;
    life = P.fin.life; disc = P.fin.disc; tax = P.fin.tax; ramp = P.fin.ramp; dep = capex/life;
    CF = zeros(life+1, 1); CF(1) = -(capex + wc);
    for t = 1:life
        ebitda_t = (rev_tot - opex_var)*ramp(t) - fixed;
        CF(t+1) = ebitda_t - max(0, ebitda_t - dep)*tax + (t == life)*wc;
    end
    E.NPV = sum(CF ./ ((1 + disc).^(0:life)'));
end

function y = nrm(x), mn = min(x); mx = max(x); if mx-mn<1e-12, y=zeros(size(x)); else, y=(x-mn)/(mx-mn); end; end
function y = clip01(x), y = min(max(x, 0), 1); end