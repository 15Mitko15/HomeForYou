import { createContext, useContext, ReactNode } from "react";
import { useAsync } from "../hooks/useAsync";
import { cityService } from "../services/city";
import { CitySchema } from "../schemas/citySchemas";

type CitiesContextType = {
  cities: CitySchema[];
};

const CitiesContext = createContext<CitiesContextType | undefined>(undefined);

export const CitiesProvider = ({ children }: { children: ReactNode }) => {
  const { data: cities = [] } = useAsync(async () => {
    const { result } = await cityService.getAllCities();
    return result;
  }, []);

  return (
    <CitiesContext.Provider value={{ cities }}>
      {children}
    </CitiesContext.Provider>
  );
};

export const useCities = () => {
  const ctx = useContext(CitiesContext);
  if (!ctx) throw new Error("useCities must be used inside CitiesProvider");
  return ctx;
};
