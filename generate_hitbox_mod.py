import os
import textwrap
import subprocess
import zipfile
import shutil

PROJECT = "HitboxModProject"
GROUP = "com.example"
MODID = "hitboxmod"
PACKAGE = f"{GROUP}.{MODID}".replace(".", "/")

GRADLE_VERSION = "8.7"
GRADLE_ZIP = f"gradle-{GRADLE_VERSION}-bin.zip"

def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(content).lstrip("\n"))

def install_gradle_wrapper(project_dir):
    if not os.path.exists(GRADLE_ZIP):
        print(f"ERROR: {GRADLE_ZIP} not found.")
        print("Please download it manually and place it next to this script.")
        exit(1)

    print("Extracting local Gradle ZIP…")
    with zipfile.ZipFile(GRADLE_ZIP, "r") as z:
        z.extractall(project_dir)

    gradle_home = os.path.join(project_dir, f"gradle-{GRADLE_VERSION}")
    wrapper_src = os.path.join(gradle_home, "lib")
    wrapper_dest = os.path.join(project_dir, "gradle", "wrapper")
    os.makedirs(wrapper_dest, exist_ok=True)

    for file in os.listdir(wrapper_src):
        if "gradle-wrapper" in file and file.endswith(".jar"):
            shutil.copy(os.path.join(wrapper_src, file),
                        os.path.join(wrapper_dest, "gradle-wrapper.jar"))

    write(os.path.join(wrapper_dest, "gradle-wrapper.properties"), f"""
    distributionBase=GRADLE_USER_HOME
    distributionPath=wrapper/dists
    distributionUrl=https\\://services.gradle.org/distributions/gradle-{GRADLE_VERSION}-bin.zip
    zipStoreBase=GRADLE_USER_HOME
    zipStorePath=wrapper/dists
    """)

    write(os.path.join(project_dir, "gradlew"), """#!/bin/sh
DIR="$( cd "$( dirname "$0" )" && pwd )"
java -cp "$DIR/gradle/wrapper/gradle-wrapper.jar" org.gradle.wrapper.GradleWrapperMain "$@"
""")

    write(os.path.join(project_dir, "gradlew.bat"), """@echo off
set DIR=%~dp0
java -cp "%DIR%gradle\\wrapper\\gradle-wrapper.jar" org.gradle.wrapper.GradleWrapperMain %*
""")

    os.chmod(os.path.join(project_dir, "gradlew"), 0o755)
    shutil.rmtree(gradle_home)

def main():
    project_dir = os.path.abspath(PROJECT)
    print("Creating project:", project_dir)
    os.makedirs(project_dir, exist_ok=True)

    write(os.path.join(project_dir, "settings.gradle"), f"""
    pluginManagement {{
        repositories {{
            maven {{ url = "https://maven.fabricmc.net/" }}
            gradlePluginPortal()
        }}
    }}
    rootProject.name = '{MODID}'
    """)

    write(os.path.join(project_dir, "gradle.properties"), """
    minecraft_version=1.20.1
    yarn_mappings=1.20.1+build.10
    loader_version=0.14.21
    fabric_version=0.91.0+1.20.1
    """)

    write(os.path.join(project_dir, "build.gradle"), """
    plugins {
        id 'fabric-loom' version '1.4.10'
        id 'java'
    }

    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17

    repositories {
        mavenCentral()
        maven { url = "https://maven.fabricmc.net/" }
    }

    dependencies {
        minecraft "com.mojang:minecraft:${minecraft_version}"
        mappings "net.fabricmc:yarn:${yarn_mappings}:v2"
        modImplementation "net.fabricmc:fabric-loader:${loader_version}"
        modImplementation "net.fabricmc.fabric-api:fabric-api:${fabric_version}"
    }
    """)

    write(os.path.join(project_dir, "src/main/resources/fabric.mod.json"), f"""
    {{
      "schemaVersion": 1,
      "id": "{MODID}",
      "version": "1.0.0",
      "name": "Hitbox Mod",
      "environment": "client",
      "entrypoints": {{
        "client": ["{GROUP}.{MODID}.HitboxMod"]
      }},
      "mixins": ["modid.mixins.json"],
      "depends": {{
        "fabricloader": ">=0.14.0",
        "fabric": "*",
        "minecraft": "1.20.1"
      }}
    }}
    """)

    write(os.path.join(project_dir, "src/main/resources/modid.mixins.json"), f"""
    {{
      "required": true,
      "package": "{GROUP}.{MODID}",
      "compatibilityLevel": "JAVA_17",
      "client": [],
      "injectors": {{ "defaultRequire": 1 }}
    }}
    """)

    write(os.path.join(project_dir, f"src/main/java/{PACKAGE}/HitboxMod.java"), """
    package com.example.hitboxmod;

    import net.fabricmc.api.ClientModInitializer;

    public class HitboxMod implements ClientModInitializer {
        @Override
        public void onInitializeClient() {
            System.out.println("Hitbox Mod Loaded!");
        }
    }
    """)

    print("Installing Gradle Wrapper (offline)…")
    install_gradle_wrapper(project_dir)

    print("Running gradlew build…")
    subprocess.run(["cmd", "/c", "gradlew build"], cwd=project_dir)

    output_dir = os.path.join(project_dir, "mods")
    os.makedirs(output_dir, exist_ok=True)

    for file in os.listdir(os.path.join(project_dir, "build/libs")):
        if file.endswith(".jar"):
            shutil.copy(
                os.path.join(project_dir, "build/libs", file),
                os.path.join(output_dir, "hitboxmod.jar")
            )

    print("\nDone! JAR is in HitboxModProject/mods/hitboxmod.jar")

if __name__ == "__main__":
    main()
