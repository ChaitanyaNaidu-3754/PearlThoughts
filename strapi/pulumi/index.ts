import * as pulumi from "@pulumi/pulumi";
import * as docker from "@pulumi/docker";

// NOTE: This is a minimal Pulumi program showing how to build and push a Strapi image.
// You will need to configure a container registry (Docker Hub or GitHub Container Registry)
// and a cloud provider for the database (or use a managed DB provider)

const config = new pulumi.Config();
const imageName = config.require("imageName");

const image = new docker.Image("strapi-image", {
    build: { context: "./strapi" },
    imageName: imageName,
});

export const builtImage = image.imageName;
