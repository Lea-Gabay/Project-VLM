from configurations import configs
import plots_utils as pl 

if __name__ == "__main__":
    points, params = pl.generate_scatter_images(configs)
    print(" Imagens geradas com sucesso!")

