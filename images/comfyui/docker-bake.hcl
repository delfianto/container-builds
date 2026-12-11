variable "IMAGE_NAME" {
  type    = string
  default = "ghcr.io/delfianto/comfyui-app"
}

variable "BASE_IMAGE" {
  type    = string
  default = "ghcr.io/delfianto/python-cuda:13.5.1"
}

variable "BASE_DIGEST" {
  type    = string
  default = ""
}

variable "COMFYUI_REPOSITORY" {
  type    = string
  default = "https://github.com/Comfy-Org/ComfyUI.git"
}

variable "COMFYUI_REF" {
  type    = string
  default = "latest-stable"
}

variable "COMFYUI_VERSION" {
  type    = string
  default = "latest"
}

variable "IMAGE_PROXY_NAME" {
  type    = string
  default = "ghcr.io/delfianto/comfyui-proxy"
}

variable "PROXY_VERSION" {
  type    = string
  default = "0.1.6"
}

group "default" {
  targets = ["comfyui", "proxy"]
}

target "comfyui" {
  context    = "."
  dockerfile = "Dockerfile"
  platforms  = ["linux/amd64"]
  tags       = ["${IMAGE_NAME}:latest", "${IMAGE_NAME}:${COMFYUI_VERSION}"]
  args = {
    BASE_IMAGE         = BASE_IMAGE
    BASE_DIGEST        = BASE_DIGEST
    COMFYUI_REPOSITORY = COMFYUI_REPOSITORY
    COMFYUI_REF        = COMFYUI_REF
    COMFYUI_VERSION    = COMFYUI_VERSION
  }
  output = ["type=docker"]
}

target "proxy" {
  context    = "."
  dockerfile = "Dockerfile.proxy"
  platforms  = ["linux/amd64"]
  tags       = ["${IMAGE_PROXY_NAME}:latest", "${IMAGE_PROXY_NAME}:${PROXY_VERSION}"]
  args = {
    PROXY_VERSION = PROXY_VERSION
  }
  output = ["type=docker"]
}
