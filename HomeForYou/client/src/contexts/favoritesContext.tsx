import { createContext, ReactNode, useContext } from "react";
import { useAsync } from "../hooks/useAsync";
import { PropertySchema } from "../schemas/propertySchema";
import { favoriteService } from "../services/favorite";
import { useCurrentUser } from "./CurrentUser";

type FavoritesContextType = {
  favorites: PropertySchema[];
  loading: boolean;
  error: unknown;
  reload: () => void;
};

const FavoritesContext = createContext<FavoritesContextType | undefined>(
  undefined
);

export const FavoritesProvider = ({ children }: { children: ReactNode }) => {
  const userId = useCurrentUser()?.userId;

  const { data, loading, error, reload } = useAsync(async () => {
    if (!userId) return { userId, favorites: [] };
    const { result } = await favoriteService.getFavorites();
    return { userId, favorites: result };
  }, [userId]);

  // Never show the previous user's favorites while the new ones are loading.
  const favorites = data && data.userId === userId ? data.favorites : [];

  return (
    <FavoritesContext.Provider value={{ favorites, loading, error, reload }}>
      {children}
    </FavoritesContext.Provider>
  );
};

export const useFavorites = () => {
  const ctx = useContext(FavoritesContext);
  if (!ctx)
    throw new Error("useFavorites must be used inside FavoritesProvider");
  return ctx;
};
