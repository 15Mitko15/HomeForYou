import { PropertySchema } from "../schemas/propertySchema";
import { http } from "./http";

export class FavoriteService {
  async getFavorites() {
    return await http.get<PropertySchema[]>("/users/me/favorites/", {});
  }

  async addFavorite(propertyId: number) {
    await http.put<void>(`/users/me/favorites/${propertyId}`, {});
  }

  async removeFavorite(propertyId: number) {
    await http.delete<void>(`/users/me/favorites/${propertyId}`, {});
  }
}

export const favoriteService = new FavoriteService();
