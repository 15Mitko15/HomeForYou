import {
  PropertyPageSchema,
  PropertySchema,
  PropertyWriteSchema,
} from "../schemas/propertySchema";
import { http } from "./http";

export class PropertyService {
  async search(query: Record<string, string>) {
    return await http.get<PropertyPageSchema>("/property/", { query });
  }

  async getPropertyById(id: number) {
    return await http.get<PropertySchema>(`/property/${id}`, {});
  }

  async createNewProperty(body: PropertyWriteSchema) {
    return await http.post<PropertySchema>("/property/add", { body });
  }

  async updateProperty(id: number, body: PropertyWriteSchema) {
    return await http.put<PropertySchema>(`/property/${id}`, { body });
  }

  async deleteProperty(id: number) {
    await http.delete<void>(`/property/${id}`, {});
  }
}

export const propertyService = new PropertyService();
