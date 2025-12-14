import json
from pprint import pp

import image


def main():
    with open('/Users/israel/Projects/figs_means_db/source_images.json', 'r') as file:
        images_configs = json.load(file)
    
    healty_figs = images_configs['0']
    infected_figs = images_configs['1']
    
    for conf in healty_figs:
        for fig_image_means, fig_images_std in image.band_means_per_image(conf, 0):
            fig_image_means.to_csv('/Users/israel/Projects/figs_means_db/db/figs_means_v3.csv',
                                   index=False, mode='a+', header=False)
            fig_images_std.to_csv('/Users/israel/Projects/figs_means_db/db/figs_std_v3.csv',
                                   index=False, mode='a+', header=False)
    
    for conf in infected_figs:
        for fig_image_means, fig_images_std in image.band_means_per_image(conf, 1):
            fig_image_means.to_csv('/Users/israel/Projects/figs_means_db/db/figs_means_v3.csv',
                                   index=False, mode='a+', header=False)
            fig_images_std.to_csv('/Users/israel/Projects/figs_means_db/db/figs_std_v3.csv',
                                   index=False, mode='a+', header=False)


if __name__ == '__main__':
    main()
