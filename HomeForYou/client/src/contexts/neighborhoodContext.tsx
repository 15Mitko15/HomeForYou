import { createContext, useContext, ReactNode } from "react";
import { useAsync } from "../hooks/useAsync";
import { neighborhoodService } from "../services/neighborhood";
import { NeighborhoodSchema } from "../schemas/neighborhoodSchemas";

type NeighborhoodsContextType = {
  neighborhoods: NeighborhoodSchema[];
};

const NeighborhoodsContext = createContext<
  NeighborhoodsContextType | undefined
>(undefined);

export const NeighborhoodsProvider = ({
  children,
}: {
  children: ReactNode;
}) => {
  const { data: neighborhoods = [] } = useAsync(async () => {
    const { result } = await neighborhoodService.getAllNeighborhoods();
    return result;
  }, []);

  return (
    <NeighborhoodsContext.Provider value={{ neighborhoods }}>
      {children}
    </NeighborhoodsContext.Provider>
  );
};

export const useNeighborhoods = () => {
  const ctx = useContext(NeighborhoodsContext);
  if (!ctx)
    throw new Error(
      "useNeighborhoods must be used inside NeighborhoodsProvider"
    );
  return ctx;
};
