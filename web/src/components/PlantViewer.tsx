// Contrato del visor 3D (la implementación llega en otro commit). No cambiar la firma.
export type PlantSize = 200 | 400 | 800;
export const PLANT_SIZES: PlantSize[] = [200, 400, 800];
export const AREAS = ["recepcion", "secado", "extraccion", "laboratorio", "pirolisis", "digestores", "energia"] as const;
export type Area = (typeof AREAS)[number];

export interface PlantViewerProps {
  /** Planta mostrada. Si se omite, el visor maneja su propio selector. */
  size?: PlantSize;
  onSizeChange?: (size: PlantSize) => void;
  /** Oculta las píldoras de tamaño (cuando la página ya tiene su selector). */
  hideSizePicker?: boolean;
  className?: string;
}

export default function PlantViewer({ className = "" }: PlantViewerProps) {
  return <div className={`aspect-[4/3] w-full rounded-3xl bg-carbon ${className}`} />;
}
