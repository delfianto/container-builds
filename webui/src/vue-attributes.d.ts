import "vue";

declare module "vue" {
  interface HTMLAttributes {
    "data-theme"?: string;
  }
}
